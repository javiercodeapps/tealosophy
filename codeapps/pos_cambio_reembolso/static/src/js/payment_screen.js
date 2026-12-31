/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";

patch(PaymentScreen.prototype, {
    onMounted() {
        super.onMounted();
        this.preloadCambioReembolsoPayment();
    },

    /**
     * When the payment screen opens on a sale and there is CAMBIO / REEMBOLSO
     * money pending from previous returns, a payment line is added
     * automatically with the pending amount (limited to the amount due), so
     * the exchange sale is ready to be validated.
     */
    preloadCambioReembolsoPayment() {
        const pos = this.pos;
        const order = this.currentOrder;
        const pending = pos.cambioReembolsoPending || 0;
        if (pending <= 0 || order.isRefund || order.uiState.cambioReembolsoPreloaded) {
            return;
        }
        const due = order.remainingDue;
        if (due <= 0) {
            return;
        }
        if (order.payment_ids.some((p) => pos.isCambioReembolsoMethod(p.payment_method_id))) {
            order.uiState.cambioReembolsoPreloaded = true;
            return;
        }
        const method = pos.config.paymentMethods.find((m) => pos.isCambioReembolsoMethod(m));
        if (!method) {
            return;
        }
        const result = order.addPaymentline(method);
        if (!result.status) {
            return;
        }
        order.uiState.cambioReembolsoPreloaded = true;
        const amount = Math.min(pending, due);
        result.data.setAmount(amount);
        this.numberBuffer.set(amount.toString());
    },
});
