/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { FormController } from "@web/views/form/form_controller";

patch(FormController.prototype, {
    /**
     * "Update From ARCA" button of the PoS partner dialog: save the pending
     * changes, update the partner from the ARCA padron (l10n_ar_edi_ux) and
     * close the dialog so the PoS re-reads the updated partner.
     */
    async updatePartnerFromAfip() {
        const pos = this.env.services.pos;
        if (!pos || this.model.root.resModel !== "res.partner") {
            return;
        }
        const record = this.model.root;
        const ui = this.env.services.ui;
        ui.block();
        try {
            const saved = await record.save({
                reload: false,
                onError: (error, options) => this.onSaveError(error, options, false),
            });
            if (!saved) {
                return;
            }
            await this.env.services.orm.call(
                "res.partner",
                "button_update_data_from_afip",
                [[record.resId]]
            );
            pos.notification.add(_t("Data updated from ARCA"), { type: "info" });
            await this.props.onSave(record);
        } finally {
            ui.unblock();
        }
    },
});
