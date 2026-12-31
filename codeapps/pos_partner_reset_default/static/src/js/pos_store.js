/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/services/pos_store";

patch(PosStore.prototype, {
    /**
     * A new sale must never carry over the previous sale's customer: when no
     * partner is passed explicitly, fall back to the default one
     * ("Consumidor Final" for Argentinean companies, see l10n_ar_pos).
     */
    createOrderIfNeeded(data = {}) {
        if (!("partner_id" in data)) {
            return super.createOrderIfNeeded({ ...data, partner_id: this.getDefaultPartnerId() });
        }
        return super.createOrderIfNeeded(data);
    },

    /**
     * Reused empty orders (end of sale, saved order, ...) get the default
     * partner instead of keeping whatever they had (or nothing).
     */
    getEmptyOrder(data = {}) {
        if (!("partner_id" in data)) {
            data = { ...data, partner_id: this.getDefaultPartnerId() };
        }
        return super.getEmptyOrder(data);
    },
});
