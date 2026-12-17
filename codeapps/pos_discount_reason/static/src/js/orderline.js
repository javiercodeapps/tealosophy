/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { Orderline } from "@point_of_sale/app/components/orderline/orderline";

patch(Orderline.prototype, {
    get infoListClasses() {
        if (this.line.discount_reason) {
            return "gap-2 mt-1";
        }
        return super.infoListClasses;
    },
});
