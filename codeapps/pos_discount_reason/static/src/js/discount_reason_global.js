/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { ControlButtons } from "@point_of_sale/app/screens/product_screen/control_buttons/control_buttons";
import { makeAwaitable } from "@point_of_sale/app/utils/make_awaitable_dialog";
import { DiscountReasonPopup } from "./discount_reason_popup";

// Global discount (pos_discount) creates a separate discount line instead of
// setting `discount` on the order lines, so it never goes through
// `setDiscountFromUI`. Ask for the reason when the Discount button is used.
patch(ControlButtons.prototype, {
    async applyDiscount(percent, type) {
        if (!this.pos.config.discount_reason || !percent) {
            return super.applyDiscount(percent, type);
        }

        const order = this.pos.getOrder();
        const reason = await makeAwaitable(this.dialog, DiscountReasonPopup, {
            title: _t("Discount Reason"),
            startingValue: order.discountLines?.[0]?.discount_reason || "",
            placeholder: _t("Discount Reason"),
        });
        return this.pos.applyDiscount(percent, type, order, reason);
    },
});

patch(PosStore.prototype, {
    async applyDiscount(value, type = "percent", order = this.getOrder(), discountReason) {
        const result = await super.applyDiscount(value, type, order);
        if (!this.config.discount_reason) {
            return result;
        }

        // Keep the reason when the discount lines are re-created (e.g. a line
        // with other taxes is added after the discount was applied).
        const reason = (
            discountReason ||
            order?.discountLines?.[0]?.discount_reason ||
            ""
        ).trim();
        if (!reason) {
            return result;
        }

        for (const line of order.discountLines || []) {
            line.discount_reason = reason;
        }
        return result;
    },
});
