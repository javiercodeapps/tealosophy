from odoo import _, models


class MrpWorkorder(models.Model):
    _inherit = 'mrp.workorder'

    def action_omni_scale_wizard(self):
        """Abre el wizard de pesaje sobre la producción del work order."""
        self.ensure_one()
        if not self.production_id:
            return {}
        return self.production_id.action_omni_scale_wizard()
