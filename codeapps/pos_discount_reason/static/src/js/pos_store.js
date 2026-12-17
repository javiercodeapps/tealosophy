/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { makeAwaitable } from "@point_of_sale/app/utils/make_awaitable_dialog";
import { DiscountReasonPopup } from "./discount_reason_popup";

patch(PosStore.prototype, {
    async setDiscountFromUI(line, val) {
        const result = await super.setDiscountFromUI(line, val);
        if (!this.config.discount_reason) {
            return result;
        }

        if (!(line.discount > 0)) {
            line.discount_reason = "";
            for (const comboLine of line.combo_line_ids || []) {
                comboLine.discount_reason = "";
            }
            return result;
        }

        const reason = await makeAwaitable(this.dialog, DiscountReasonPopup, {
            title: _t("Discount Reason"),
            startingValue: line.discount_reason || "",
            placeholder: _t("Discount Reason"),
        });
        if (reason !== undefined && reason !== null) {
            const normalizedReason = reason.trim();
            line.discount_reason = normalizedReason;
            for (const comboLine of line.combo_line_ids || []) {
                comboLine.discount_reason = normalizedReason;
            }
        }
        return result;
    },
});
