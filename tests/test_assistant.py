import pathlib

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.core.models import SiteSettings

ROOT = pathlib.Path(__file__).resolve().parent.parent


class VirtualAssistantTests(TestCase):
    def setUp(self):
        self.s = SiteSettings.load()

    def home(self):
        return self.client.get("/")

    def test_hidden_by_default(self):
        self.assertNotContains(self.home(), "zva-mascot")
        self.assertNotContains(self.home(), "assistant.js")

    def test_needs_a_chatbot_id(self):
        self.s.assistant_enabled = True
        self.s.save()
        self.assertNotContains(self.home(), "zva-mascot")

    def test_shown_when_enabled_with_id(self):
        self.s.assistant_enabled, self.s.assistant_chatbot_id = True, "abc123XYZ"
        self.s.save()
        page = self.home()
        self.assertContains(page, 'data-chatbot-id="abc123XYZ"')
        self.assertContains(page, "js/assistant.js")
        self.assertContains(page, "css/assistant.css")

    def test_zapier_script_is_not_loaded_with_the_page(self):
        self.s.assistant_enabled, self.s.assistant_chatbot_id = True, "abc123XYZ"
        self.s.save()
        self.assertNotContains(self.home(), "interfaces.zapier.com")  # loaded by JS on first hover or click only

    def test_chatbot_id_rejects_unsafe_characters(self):
        field = SiteSettings._meta.get_field("assistant_chatbot_id")
        field.run_validators("cmx1wys2k001cz0r2kagbpj1b")
        with self.assertRaises(ValidationError):
            field.run_validators('x"><script>alert(1)</script>')

    def test_staff_checkin_screen_never_shows_the_robot(self):
        self.assertIn("{% block assistant %}{% endblock %}", (ROOT / "templates/registrations/checkin.html").read_text())

    def test_assistant_has_no_upgrade_or_payment_code(self):
        js = (ROOT / "static/js/assistant.js").read_text().lower()
        for word in ("upgrade", "payment", "premium", "celebrat"):
            self.assertNotIn(word, js)
