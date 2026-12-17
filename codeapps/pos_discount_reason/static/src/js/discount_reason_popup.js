/** @odoo-module **/

import { usePos } from "@point_of_sale/app/hooks/pos_hook";
import { TextInputPopup } from "@point_of_sale/app/components/popups/text_input_popup/text_input_popup";

export class DiscountReasonPopup extends TextInputPopup {
    static template = "pos_discount_reason.DiscountReasonPopup";
    static components = { ...TextInputPopup.components };

    setup() {
        super.setup();
        this.pos = usePos();
        this.keyboardRows = ["1234567890", "qwertyuiop", "asdfghjklñ", "zxcvbnm"];
    }

    get showVirtualKeyboard() {
        return Boolean(this.pos.config?.discount_reason_virtual_keyboard);
    }

    onVirtualKey(key) {
        if (key === "Backspace") {
            this.state.inputValue = this.state.inputValue.slice(0, -1);
        } else if (key === "Space") {
            this.state.inputValue += " ";
        } else {
            this.state.inputValue += key;
        }
    }
}
