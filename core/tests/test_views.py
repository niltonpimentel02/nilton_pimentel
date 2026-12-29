from django.core import mail
from django.test import override_settings
from django.urls import reverse

from core import views


def _valid_contact_data():
    return {
        'firstname': 'Nilton',
        'lastname': 'Pimentel',
        'email': 'email@example.com',
        'phone': '111111111111111',
        'subject': 'E-mail Enviado Pelo Site Testig',
        'message': 'Testing Testing Testing Testing Testing Testing Testing '
                   'Testing Testing Testing Testing Testing Testing Testing',
        'cf-turnstile-response': 'test-token',
    }


def test_home_shows_portfolio_sections(client):
    response = client.get('/')
    assert response.status_code == 200
    for section in (b'id="sobre"', b'id="projetos"', b'id="contato"'):
        assert section in response.content


def test_legacy_contact_url_redirects_to_contact_section(client):
    response = client.get('/contato/')
    assert response.status_code == 302
    assert response.url == '/#contato'


def test_valid_contact_redirects_to_contact_section(
    client, mailoutbox, monkeypatch
):
    monkeypatch.setattr(views, 'verify_turnstile', lambda token: True)
    response = client.post(reverse('core:contact'), _valid_contact_data())
    assert response.status_code == 302
    assert response.url == '/#contato'
    assert len(mailoutbox) == 1


def test_mail(mailoutbox):
    mail.send_mail('subject', 'body', 'from@example.com', ['to@example.com'])
    assert len(mailoutbox) == 1
    m = mailoutbox[0]
    assert m.subject == 'subject'
    assert m.body == 'body'
    assert m.from_email == 'from@example.com'
    assert list(m.to) == ['to@example.com']


@override_settings(DEBUG=False)
def test_contact_form_email_from(client, mailoutbox, monkeypatch):
    monkeypatch.setattr(
        views,
        'verify_turnstile',
        lambda token: token == 'test-token',
    )
    client.post(reverse('core:contact'), _valid_contact_data())
    email = mailoutbox[0]
    expected = 'contato@niltonpimentel.com.br'
    assert expected == email.from_email


@override_settings(DEBUG=False)
def test_contact_form_does_not_send_email_when_turnstile_fails(
    client, mailoutbox, monkeypatch
):
    monkeypatch.setattr(views, 'verify_turnstile', lambda token: False)

    response = client.post(reverse('core:contact'), _valid_contact_data())

    assert response.status_code == 200
    assert not mailoutbox
    assert b'A verifica' in response.content


@override_settings(DEBUG=False)
def test_contact_form_does_not_send_email_without_turnstile_token(
    client, mailoutbox, monkeypatch
):
    monkeypatch.setattr(views, 'verify_turnstile', lambda token: bool(token))
    data = _valid_contact_data()
    data.pop('cf-turnstile-response')

    response = client.post(reverse('core:contact'), data)

    assert response.status_code == 200
    assert not mailoutbox


def test_contact_form_status_code_200(client):
    response = client.post(reverse('core:contact'))
    assert response.status_code == 200


@override_settings(DEBUG=True)
def test_contact_page_hides_turnstile_in_debug(client):
    response = client.get(reverse('core:contact'))
    assert b'cf-turnstile' not in response.content
    assert b'challenges.cloudflare.com/turnstile' not in response.content


@override_settings(DEBUG=False)
def test_contact_page_shows_turnstile_outside_debug(client):
    response = client.get(reverse('core:contact'))
    assert b'cf-turnstile' in response.content
    assert b'challenges.cloudflare.com/turnstile' in response.content


@override_settings(DEBUG=False, UMAMI_WEBSITE_ID='test-website-id')
def test_contact_page_includes_umami_when_configured(client):
    response = client.get(reverse('core:contact'))
    assert b'https://analytics.niltonpimentel.com.br/script.js' in response.content
    assert b'data-website-id="test-website-id"' in response.content


@override_settings(DEBUG=False, UMAMI_WEBSITE_ID='')
def test_contact_page_omits_umami_without_website_id(client):
    response = client.get(reverse('core:contact'))
    assert b'analytics.niltonpimentel.com.br/script.js' not in response.content


@override_settings(DEBUG=True, UMAMI_WEBSITE_ID='test-website-id')
def test_contact_page_omits_umami_in_debug(client):
    response = client.get(reverse('core:contact'))
    assert b'analytics.niltonpimentel.com.br/script.js' not in response.content
