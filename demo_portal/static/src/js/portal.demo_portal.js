import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.demo_portal_portal_date = publicWidget.Widget.extend({
    selector: ".input-group.date",

    start: function () {
        let input = this.el.querySelector("input");
        if (input && !input.classList.contains("o_website_form_clock")) {
            this._disableDateTimePicker = this.call("datetime_picker", "create", {
                target: input,
                pickerProps: {
                    type: input.classList.contains("o_website_form_date") ? "date" : "datetime",
                },
            }).enable();
        }
        return this._super.apply(this, arguments);
    },
    destroy: function () {
        if (this._disableDateTimePicker) {
            this._disableDateTimePicker();
        }
        this._super.apply(this, arguments);
    },
});
