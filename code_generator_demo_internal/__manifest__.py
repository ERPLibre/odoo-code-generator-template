{
    "name": "Setup testing environment for internal view code generator",
    "category": "Uncategorized",
    "version": "18.0.1.0.0",
    "author": "TechnoLibre",
    "license": "AGPL-3",
    "depends": [
        "code_generator",
        "code_generator_hook",
    ],
    "installable": True,
    "post_init_hook": "post_init_hook",
    "uninstall_hook": "uninstall_hook",
}
