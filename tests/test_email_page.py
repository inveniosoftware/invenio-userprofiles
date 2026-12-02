# SPDX-FileCopyrightText: 2026 CERN.
# SPDX-License-Identifier: MIT

"""Tests for the Email page."""

import re
from types import SimpleNamespace

from flask import url_for
from flask_menu import current_menu
from helpers import login, sign_up
from invenio_accounts.models import User
from invenio_accounts.testutils import reauth_user_via_session

from invenio_userprofiles.views import is_email_page_enabled


def _email_url(app):
    with app.test_request_context():
        return url_for("invenio_userprofiles.email")


def _email_data(email, email_repeat=None):
    if email_repeat is None:
        email_repeat = email
    return {"email-email": email, "email-email_repeat": email_repeat}


def _get_user(app, email):
    with app.test_request_context():
        return User.query.filter_by(email=email).one_or_none()


def _is_disabled(page, field_name):
    """Return whether the input called ``field_name`` is disabled."""
    match = re.search(rf'<input[^>]*name="{field_name}"[^>]*>', page)
    return "disabled" in match.group(0)


def test_locked_page_shows_the_box(app):
    url = _email_url(app)
    with app.test_client() as client:
        sign_up(app, client)
        login(app, client)

        page = client.get(url).get_data(as_text=True)
        assert "Change e-mail" in page
        assert _is_disabled(page, "email-email")
        assert _is_disabled(page, "email-email_repeat")


def test_locked_page_doesnt_change_the_email(app):
    url = _email_url(app)
    mail = app.extensions["mail"]
    with app.test_client() as client:
        sign_up(app, client)
        login(app, client)

        with mail.record_messages() as outbox:
            response = client.post(
                url,
                data=_email_data("new@test.org"),
                headers={"Referer": f"http://localhost{url}"},
            )
        assert response.status_code == 302
        assert response.location.endswith(url)
        assert outbox == []

    assert _get_user(app, app.config["TEST_USER_EMAIL"]) is not None
    assert _get_user(app, "new@test.org") is None


def test_unlocked_page_changes_the_email(app):
    url = _email_url(app)
    mail = app.extensions["mail"]
    with app.test_client() as client:
        sign_up(app, client)
        login(app, client)
        reauth_user_via_session(client)

        page = client.get(url).get_data(as_text=True)
        assert "Change e-mail" not in page
        assert not _is_disabled(page, "email-email")

        with mail.record_messages() as outbox:
            response = client.post(url, data=_email_data("new@test.org"))
        assert response.status_code == 303
        # The verification email goes to the new address
        assert len(outbox) == 1
        assert outbox[0].recipients == ["new@test.org"]

    user = _get_user(app, "new@test.org")
    assert user is not None
    assert user.confirmed_at is None


def test_same_email_changes_nothing(app):
    url = _email_url(app)
    mail = app.extensions["mail"]
    with app.test_client() as client:
        sign_up(app, client)
        login(app, client)
        reauth_user_via_session(client)

        with mail.record_messages() as outbox:
            client.post(url, data=_email_data(app.config["TEST_USER_EMAIL"]))
        assert outbox == []

        with client.session_transaction() as sess:
            flashes = sess.get("_flashes", [])
        assert ("info", "This is already your email address.") in flashes


def test_email_validation(app):
    url = _email_url(app)
    other_email = "existing@test.org"
    with app.test_client() as client:
        sign_up(app, client, email=other_email, password="123456")

    with app.test_client() as client:
        sign_up(app, client)
        login(app, client)
        reauth_user_via_session(client)

        response = client.post(url, data=_email_data(other_email))
        page = response.get_data(as_text=True)
        assert "existing@test.org is already associated with an account." in page

        response = client.post(url, data=_email_data(""))
        assert "Email not provided" in response.get_data(as_text=True)

        response = client.post(url, data=_email_data("sadfsdfs"))
        assert "Invalid email address" in response.get_data(as_text=True)

        response = client.post(url, data=_email_data("new@test.org", "typo@test.org"))
        assert "Email addresses do not match." in response.get_data(as_text=True)


def test_profile_doesnt_change_the_email(app):
    with app.test_request_context():
        profile_url = url_for("invenio_userprofiles.profile")

    with app.test_client() as client:
        sign_up(app, client)
        login(app, client)
        reauth_user_via_session(client)

        page = client.get(profile_url).get_data(as_text=True)
        assert "profile-email" not in page

        data = {
            "profile-username": "test",
            "profile-full_name": "Test User",
            "profile-affiliations": "",
            "profile-email": "new@test.org",
            "profile-email_repeat": "new@test.org",
            "submit": "profile",
        }
        client.post(profile_url, data=data)

    assert _get_user(app, "new@test.org") is None


def test_menu_has_the_email_page(app):
    with app.test_request_context():
        assert current_menu.submenu("settings.email", auto_create=False)


def test_hidden_without_local_login(app_without_local_login):
    app = app_without_local_login
    assert "invenio_userprofiles.email" not in app.view_functions
    with app.test_request_context():
        assert not current_menu.submenu("settings.email", auto_create=False)


def test_is_email_page_enabled():
    def make_app(**config):
        app_config = {
            "USERPROFILES_EMAIL_ENABLED": True,
            "USERPROFILES_READ_ONLY": False,
            "ACCOUNTS_LOCAL_LOGIN_ENABLED": True,
            "SECURITY_REGISTERABLE": True,
        }
        app_config.update(config)
        return SimpleNamespace(config=app_config)

    assert is_email_page_enabled(make_app())
    assert not is_email_page_enabled(make_app(USERPROFILES_EMAIL_ENABLED=False))
    assert not is_email_page_enabled(make_app(USERPROFILES_READ_ONLY=True))
    assert not is_email_page_enabled(make_app(ACCOUNTS_LOCAL_LOGIN_ENABLED=False))
    assert not is_email_page_enabled(make_app(SECURITY_REGISTERABLE=False))
