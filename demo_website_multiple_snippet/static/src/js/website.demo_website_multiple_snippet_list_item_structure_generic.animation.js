import publicWidget from "@web/legacy/js/public/public_widget";
import {rpc} from "@web/core/network/rpc";

publicWidget.registry.demo_website_multiple_snippet_list_item_structure_generic = publicWidget.Widget.extend({
    selector: ".o_demo_website_multiple_snippet_list_item_structure_generic",

    start: function () {
        let self = this;
        this._eventList = this.$(".container");
        this._originalContent = this._eventList[0].outerHTML;
        let def = rpc("/demo_website_multiple_snippet/demo_model_portal_list").then(function (data) {
            if (data.error) {
                return;
            }

            if (!Object.keys(data).length) {
                return;
            }

            self._$loadedContent = $(data);
            self._eventList.replaceWith(self._$loadedContent);
        });

        return Promise.all([this._super.apply(this, arguments), def]);
    },
    destroy: function () {
        this._super.apply(this, arguments);
        if (this._$loadedContent) {
            this._$loadedContent.replaceWith(this._originalContent);
        }
    },
});
