/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { ComboConfiguratorPopup } from "@point_of_sale/app/components/popups/combo_configurator_popup/combo_configurator_popup";

patch(ComboConfiguratorPopup.prototype, {
    /**
     * Text shown on the combo option cards: the product POS description
     * (product.template.public_description) when it is set, otherwise the
     * product name without the leading internal reference ("[CODE] Name").
     */
    getComboCardName(product) {
        const description = product?.product_tmpl_id?.public_description;
        if (description) {
            const doc = new DOMParser().parseFromString(description, "text/html");
            const text = (doc.body.textContent || "").replace(/\s+/g, " ").trim();
            if (text) {
                return text;
            }
        }
        return (product?.display_name || "").replace(/^\[[^\]]*\]\s*/, "");
    },
});
