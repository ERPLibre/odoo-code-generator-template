import publicWidget from "@web/legacy/js/public/public_widget";
import {rpc} from "@web/core/network/rpc";

publicWidget.registry.demo_website_multiple_snippet_helloworld_structure = publicWidget.Widget.extend({
    selector: ".o_demo_website_multiple_snippet_helloworld_structure",

    start: function () {
        let self = this;
        this._eventList = this.$(".demo_website_multiple_snippet_helloworld_structure_value");
        this._originalContent = this._eventList.text();
        let def = rpc("/demo_website_multiple_snippet/helloworld").then(function (data) {
            if (data.error) {
                return;
            }

            if (!Object.keys(data).length) {
                return;
            }

            self._$loadedContent = $(data);
            self._eventList.text(data["hello"]);
        });

        return Promise.all([this._super.apply(this, arguments), def]);
    },
    destroy: function () {
        this._super.apply(this, arguments);
        if (this._$loadedContent) {
            this._eventList.text(this._originalContent);
        }
    },
});
