/** @odoo-module **/

import { Component, proxy, t, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardWidgetProps } from "@web/views/widgets/standard_widget_props";

const AGENT_URL = "http://127.0.0.1:32276";

/**
 * Widget para el wizard de pesaje: lee el peso de la balanza a través del
 * agente local de Omni Print (mismos endpoints que omni_print_pos/omni_print_mrp).
 */
export class OmniScaleWeight extends Component {
    static template = "omni_print_stock.OmniScaleWeight";

    props = useProps({
        ...standardWidgetProps,
        title: t.string().optional(),
    });

    setup() {
        this.state = proxy({
            reading: false,
            error: "",
        });
    }

    async readScale() {
        this.state.reading = true;
        this.state.error = "";
        try {
            const response = await fetch(`${AGENT_URL}/scale/weight`, {
                headers: { Accept: "application/json" },
            });
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            const data = await response.json();
            if (data.status !== "success" || typeof data.weight !== "number") {
                throw new Error("respuesta inválida");
            }
            this.props.record.update({ weight: data.weight });
        } catch (error) {
            console.warn("[omni_print_stock] fallo leyendo la balanza:", error);
            this.state.error =
                "No se pudo leer la balanza. ¿Está activo el agente Omni Print en esta PC?";
        } finally {
            this.state.reading = false;
        }
    }
}

export const omniScaleWeight = {
    component: OmniScaleWeight,
    extractProps: ({ attrs }) => ({
        title: attrs.title || "Tomar Peso",
    }),
};

registry.category("view_widgets").add("omni_scale_weight_stock", omniScaleWeight);
