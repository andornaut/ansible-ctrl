import unittest
from pathlib import Path

import yaml
from jinja2 import Environment, StrictUndefined, select_autoescape

ROLE = Path(__file__).resolve().parent.parent / "roles/letsencrypt_nginx"


class NginxConfiguration(unittest.TestCase):
    def setUp(self):
        self.defaults = yaml.safe_load((ROLE / "defaults/main.yml").read_text())
        self.template = Environment(
            autoescape=select_autoescape(default_for_string=False),
            undefined=StrictUndefined,
            trim_blocks=True,
        ).from_string((ROLE / "templates/configuration.j2").read_text())

    def render(self, site):
        return self.template.render(
            item={"item": {"domain": "example.com", **site}, "stat": {"exists": False}},
            **self.defaults,
        )

    def assert_body_limit(self, rendered, limit):
        directive = f"    client_max_body_size {limit};"
        self.assertEqual(rendered.count("client_max_body_size"), 1)
        self.assertIn(f"    server_name example.com;\n{directive}\n", rendered)

    def test_static_and_proxied_sites_inherit_the_default_limit(self):
        for site in ({}, {"proxy_port": 8080, "websocket_paths": ["/ws"]}):
            with self.subTest(site=site):
                self.assert_body_limit(self.render(site), "50m")

    def test_role_default_and_site_override(self):
        self.defaults["letsencrypt_nginx_client_max_body_size"] = "60m"
        self.assert_body_limit(self.render({"proxy_port": 8080}), "60m")
        self.assert_body_limit(self.render({"client_max_body_size": "80m", "proxy_port": 8080}), "80m")

    def test_only_a_listed_path_outranks_the_dotfile_rule(self):
        unlisted = self.render({"proxy_port": 8080}).count("location ^~")
        rendered = self.render({"proxy_port": 8080, "proxy_dotfile_paths": ["/files/"]})
        block = rendered.split("    location ^~ /files/ {\n")[1].split("\n    }\n")[0]
        self.assertIn("proxy_pass http://127.0.0.1:8080;", block)
        self.assertEqual(rendered.count("location ^~"), unlisted + 1)
        self.assertIn("    location ~ /\\. {\n        return 404;", rendered)
