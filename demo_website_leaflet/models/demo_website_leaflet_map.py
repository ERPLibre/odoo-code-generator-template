from odoo import _, api, fields, models


class DemoWebsiteLeafletMap(models.Model):
    _name = "demo.website_leaflet.map"
    _description = "Map"

    name = fields.Char(required=True)

    active = fields.Boolean(default=True)

    category_id = fields.Many2one(
        comodel_name="demo.website_leaflet.category",
        string="Category",
        ondelete="restrict",
    )

    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Company",
    )

    description = fields.Char()

    feature_id = fields.Many2many(
        comodel_name="demo.website_leaflet.map.feature",
        relation="x_demo_website_leaflet_map_demo_website_leaflet_map_feature_rel",
        column1="demo_website_leaflet_map_id",
        column2="demo_website_leaflet_map_feature_id",
        string="Features",
    )
