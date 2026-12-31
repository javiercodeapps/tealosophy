/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/services/pos_store";

patch(PosStore.prototype, {
    setup(env, deps) {
        super.setup(env, deps);
        // Money entered through the "CAMBIO / REEMBOLSO" payment method that
        // is still available to pay the next sales of the session.
        this.cambioReembolsoPending = 0;
    },

    /**
     * The "CAMBIO / REEMBOLSO" payment method is recognized by name: contains
     * "cambio" or "reembolso" (case and accent insensitive).
     */
    isCambioReembolsoMethod(method) {
        if (!method || !method.name) {
            return false;
        }
        const name = method.name
            .toLowerCase()
            .normalize("NFD")
            .replace(/[\u0300-\u036f]/g, "");
        return name.includes("cambio") || name.includes("reembolso");
    },

    getCambioReembolsoTotal(order) {
        return order.payment_ids.reduce((total, line) => {
            if (this.isCambioReembolsoMethod(line.payment_method_id)) {
                return total + (line.getAmount() || 0);
            }
            return total;
        }, 0);
    },

    updateCambioReembolsoPending(order) {
        const total = this.getCambioReembolsoTotal(order);
        if (order.isRefund) {
            // Refund paid with CAMBIO / REEMBOLSO: the money enters and stays
            // available for the next sales.
            this.cambioReembolsoPending = (this.cambioReembolsoPending || 0) + Math.abs(total);
        } else {
            // Sale paid (partly) with CAMBIO / REEMBOLSO: consume the amount used.
            this.cambioReembolsoPending = Math.max(
                0,
                (this.cambioReembolsoPending || 0) - Math.abs(total)
            );
        }
    },

    orderDone(order) {
        this.updateCambioReembolsoPending(order);
        return super.orderDone(order);
    },
});
