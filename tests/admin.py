import plantagenet
from plantagenet import app


def test_admin_unauthenticated_returns_401(cl):
    response = cl.get('/admin')
    assert response.status_code == 401


def test_admin_authenticated_returns_200(cl, login):
    login()
    response = cl.get('/admin')
    assert response.status_code == 200


def test_admin_non_admin_user_returns_403(cl, login, regular_user):
    login(regular_user)
    response = cl.get('/admin')
    assert response.status_code == 403


def test_admin_post_non_admin_user_returns_403(cl, login, regular_user):
    login(regular_user)
    response = cl.post('/admin', data={'sitename': 'New Name'})
    assert response.status_code == 403
    assert plantagenet.Options.get('sitename') is None


def test_admin_shows_current_sitename(cl, login):
    app.db.session.add(plantagenet.Option('sitename', 'My Blog'))
    app.db.session.commit()

    login()
    response = cl.get('/admin')
    assert b'My Blog' in response.data


def test_admin_post_updates_sitename(cl, login):
    login()
    response = cl.post('/admin', data={'sitename': 'New Name'})
    assert response.status_code == 302

    assert plantagenet.Options.get('sitename') == 'New Name'


def test_admin_post_ignores_empty_sitename(cl, login):
    app.db.session.add(plantagenet.Option('sitename', 'Original'))
    app.db.session.commit()

    login()
    cl.post('/admin', data={'sitename': ''})

    assert plantagenet.Options.get('sitename') == 'Original'


def test_admin_shows_current_extra_links(cl, login):
    app.db.session.add(plantagenet.Option('extra_links',
                                          'About:/pages/about.html'))
    app.db.session.commit()

    login()
    response = cl.get('/admin')
    assert b'About:/pages/about.html' in response.data


def test_admin_post_updates_extra_links(cl, login):
    login()
    cl.post('/admin', data={'sitename': '',
                            'extra_links': 'About:/pages/about.html'})

    assert plantagenet.Options.get('extra_links') == 'About:/pages/about.html'


def test_admin_post_clears_extra_links_when_empty(cl, login):
    app.db.session.add(plantagenet.Option('extra_links', 'About:/about'))
    app.db.session.commit()

    login()
    cl.post('/admin', data={'sitename': '', 'extra_links': ''})

    assert plantagenet.Options.get('extra_links') == ''


def test_admin_shows_current_copyright(cl, login):
    app.db.session.add(plantagenet.Option('copyright', '2012 - 2026'))
    app.db.session.commit()

    login()
    response = cl.get('/admin')
    assert b'2012 - 2026' in response.data


def test_admin_post_updates_copyright(cl, login):
    login()
    cl.post('/admin', data={'sitename': '', 'extra_links': '',
                            'copyright': '2012 - 2026'})

    assert plantagenet.Options.get('copyright') == '2012 - 2026'


def test_admin_shows_copyright_warning_when_year_missing(cl, login):
    from datetime import datetime
    current_year = str(datetime.now().year)
    old_year = str(int(current_year) - 1)

    app.db.session.add(plantagenet.Option('copyright', f'2012 - {old_year}'))
    app.db.session.commit()

    login()
    response = cl.get('/admin')
    assert b'Warning' in response.data


def test_admin_no_copyright_warning_when_year_present(cl, login):
    from datetime import datetime
    current_year = str(datetime.now().year)

    app.db.session.add(
        plantagenet.Option('copyright', f'2012 - {current_year}'))
    app.db.session.commit()

    login()
    response = cl.get('/admin')
    assert b'Warning' not in response.data


def test_admin_post_clears_copyright_when_empty(cl, login):
    app.db.session.add(plantagenet.Option('copyright', '2012 - 2026'))
    app.db.session.commit()

    login()
    cl.post('/admin', data={'sitename': '', 'extra_links': '',
                            'copyright': ''})

    assert plantagenet.Options.get('copyright') == ''


def test_footer_shows_copyright_string(cl):
    app.db.session.add(plantagenet.Option('copyright', '2012 - 2026'))
    app.db.session.commit()

    response = cl.get('/')
    assert b'Copyright &copy; 2012 - 2026.' in response.data


def test_footer_falls_back_to_author_when_no_copyright(cl):
    app.db.session.add(plantagenet.Option('author', 'Some Author'))
    app.db.session.commit()

    response = cl.get('/')
    assert b'Copyright &copy; Some Author.' in response.data
