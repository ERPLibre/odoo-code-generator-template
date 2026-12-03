{
    "name": "Demo Portal",
    "category": "Uncategorized",
    "version": "18.0.1.0.0",
    "author": "TechnoLibre",
    "license": "AGPL-3",
    "website": "https://technolibre.ca",
    "application": True,
    "depends": [
        "mail",
        "portal",
        "web_timeline",
        "website",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/demo_model_2_portal.xml",
        "views/demo_portal_templates.xml",
        "views/demo_model_3_portal_diagram.xml",
        "views/demo_model_portal.xml",
        "views/menu.xml",
        "views/snippets.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "demo_portal/static/src/js/portal.demo_portal.js",
            "demo_portal/static/src/js/website.demo_portal.animation.js",
            "demo_portal/static/src/scss/demo_portal.scss",
        ],
    },
    "installable": True,
}
