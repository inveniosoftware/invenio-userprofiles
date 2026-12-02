# SPDX-FileCopyrightText: 2015-2026 CERN.
# SPDX-FileCopyrightText: 2022 Northwestern University.
# SPDX-FileCopyrightText: 2023-2024 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Invenio module that adds userprofiles to the platform."""

from warnings import warn

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from flask_security.confirmable import send_confirmation_instructions
from invenio_accounts.reauth import reauth_required
from invenio_db import db
from invenio_i18n import lazy_gettext as _

from .forms import EmailForm, PreferencesForm, ProfileForm, VerificationForm
from .models import UserProfileProxy


def is_email_page_enabled(app):
    """Return whether users can change their email address on the Email page.

    Like the Change password page, it's hidden when users can't have a local
    account, for example when they only log in with ORCID or a university
    login. Their email address then comes from that login.
    """
    email_enabled = app.config.get("USERPROFILES_EMAIL_ENABLED", True)
    read_only = app.config.get("USERPROFILES_READ_ONLY", False)
    local_login_enabled = app.config.get("ACCOUNTS_LOCAL_LOGIN_ENABLED", True)
    registration_enabled = app.config.get("SECURITY_REGISTERABLE", False)

    return bool(
        email_enabled
        and not read_only
        and local_login_enabled
        and registration_enabled
    )


def create_blueprint(app):
    """Create blueprint."""
    blueprint = Blueprint(
        "invenio_userprofiles",
        __name__,
        template_folder="templates",
        url_prefix="/account/settings",
    )

    @blueprint.app_template_filter()
    def userprofile(value):
        """Retrieve user profile for a given user id."""
        warn("userprofile template filter is deprecated.", DeprecationWarning)
        return UserProfileProxy.get_by_userid(int(value))

    blueprint.add_url_rule("/profile", view_func=profile, methods=["GET", "POST"])

    if is_email_page_enabled(app):
        blueprint.add_url_rule("/email", view_func=email, methods=["GET", "POST"])

    return blueprint


@login_required
def profile():
    """View for editing a profile."""
    # Create forms
    verification_form = VerificationForm(formdata=None, prefix="verification")
    profile_form = ProfileForm(formdata=None, obj=current_user, prefix="profile")
    preferences_form = PreferencesForm(
        formdata=None, obj=current_user, prefix="preferences"
    )

    # Pick form
    is_read_only = current_app.config.get("USERPROFILES_READ_ONLY", False)
    form_name = request.form.get("submit", None)
    if form_name == "profile" and not is_read_only:
        handle_form = handle_profile_form
        form = profile_form
    elif form_name == "verification":
        handle_form = handle_verification_form
        form = verification_form
    elif form_name == "preferences":
        handle_form = handle_preferences_form
        form = preferences_form
    else:
        form = None

    # Process form
    if form:
        form.process(formdata=request.form)
        if form.validate_on_submit():
            handle_form(form)
            return redirect(url_for(".profile"), code=303)  # this endpoint

    return render_template(
        current_app.config["USERPROFILES_PROFILE_TEMPLATE"],
        verification_form=verification_form,
        profile_form=profile_form,
        preferences_form=preferences_form,
    )


@login_required
@reauth_required(methods=["POST"])
def email():
    """View for changing the email address.

    The form stays locked until the user confirms it's them by email, see
    :mod:`invenio_accounts.reauth`.
    """
    email_form = EmailForm(prefix="email")
    if email_form.validate_on_submit():
        handle_email_form(email_form)
        return redirect(url_for(".email"), code=303)  # this endpoint

    return render_template(
        current_app.config["USERPROFILES_EMAIL_TEMPLATE"],
        email_form=email_form,
    )


def handle_verification_form(form):
    """Handle email sending verification form."""
    send_confirmation_instructions(current_user)
    # NOTE: Flash message.
    flash(_("Verification email sent."), category="success")


def handle_profile_form(form):
    """Handle profile update form."""
    datastore = current_app.extensions["security"].datastore
    with db.session.begin_nested():
        form.populate_obj(current_user)
        db.session.add(current_user)
        datastore.mark_changed(id(db.session), uid=current_user.id)
    datastore.commit()
    flash(_("Profile was updated."), category="success")


def handle_email_form(form):
    """Change the email address and send a verification email to the new one."""
    new_email = form.email.data
    current_email = current_user.email.lower()
    if new_email == current_email:
        flash(_("This is already your email address."), category="info")
        return

    datastore = current_app.extensions["security"].datastore
    with db.session.begin_nested():
        current_user.email = new_email
        current_user.confirmed_at = None
        db.session.add(current_user)
        datastore.mark_changed(id(db.session), uid=current_user.id)
    datastore.commit()

    send_confirmation_instructions(current_user)
    flash(
        _(
            "Email was updated. We have sent a verification email to "
            "%(email)s. Please check it.",
            email=new_email,
        ),
        category="success",
    )


def handle_preferences_form(form):
    """Handle preferences form."""
    form.populate_obj(current_user)
    db.session.add(current_user)
    current_app.extensions["security"].datastore.commit()
    flash(_("Preferences were updated."), category="success")
