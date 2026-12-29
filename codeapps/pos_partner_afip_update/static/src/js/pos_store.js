/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { makeActionAwaitable } from "@point_of_sale/app/utils/make_awaitable_dialog";

patch(PosStore.prototype, {
    /**
     * Same as the standard implementation, but the partner dialog footer gets a
     * custom button template that adds the "Update From ARCA" button.
     */
    async editPartner(partner) {
        const record = await makeActionAwaitable(
            this.action,
            await this.data.call("res.partner", "action_open_partner_view", [partner?.id]),
            {
                props: {
                    resId: partner?.id,
                    buttonDialogTemplate: "pos_partner_afip_update.PartnerDialogButtons",
                },
                additionalContext: this.editPartnerContext(),
            }
        );
        const newPartner = await this.data.read("res.partner", record.config.resIds);
        return newPartner[0];
    },
});
