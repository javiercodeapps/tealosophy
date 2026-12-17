/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import OrderPaymentValidation from "@point_of_sale/app/utils/order_payment_validation";

patch(OrderPaymentValidation.prototype, {
    async isOrderValid(isForceValidate) {
        const config = this.pos.config;
        if (config.discount_reason && config.discount_reason_required) {
            const missingReason = this.order
                .getOrderlines()
                .some(
                    (line) =>
                        (line.discount > 0 || line.isDiscountLine) &&
                        !(line.discount_reason || "").trim()
                );
            if (missingReason) {
                this.pos.dialog.add(AlertDialog, {
                    title: _t("Discount Reason Required"),
                    body: _t("Please add Discount Reason in OrderLine."),
                });
                return false;
            }
        }
        return await super.isOrderValid(isForceValidate);
    },
});
