from datetime import datetime

import plantagenet
from plantagenet import app


def test_get_tag_returns_200(cl):
    tag = plantagenet.Tag('python')
    post = plantagenet.Post('My Post', 'content', datetime(2024, 1, 1))
    post.tags.append(tag)
    app.db.session.add(post)
    app.db.session.commit()

    response = cl.get('/tags/{}'.format(tag.id))
    assert response.status_code == 200


def test_get_tag_shows_post(cl):
    tag = plantagenet.Tag('python')
    post = plantagenet.Post('My Post', 'content', datetime(2024, 1, 1))
    post.tags.append(tag)
    app.db.session.add(post)
    app.db.session.commit()

    response = cl.get('/tags/{}'.format(tag.id))
    assert b'My Post' in response.data


def test_get_tag_hides_draft_from_unauthenticated(cl):
    tag = plantagenet.Tag('python')
    post = plantagenet.Post('Secret', 'content', datetime(2024, 1, 1),
                            is_draft=True)
    post.tags.append(tag)
    app.db.session.add(post)
    app.db.session.commit()

    response = cl.get('/tags/{}'.format(tag.id))
    assert b'Secret' not in response.data


def test_get_tag_shows_draft_to_authenticated(cl, login):
    tag = plantagenet.Tag('python')
    post = plantagenet.Post('Secret', 'content', datetime(2024, 1, 1),
                            is_draft=True)
    post.tags.append(tag)
    app.db.session.add(post)
    app.db.session.commit()

    login()
    response = cl.get('/tags/{}'.format(tag.id))
    assert b'Secret' in response.data


def test_get_untagged_only_shows_published_posts_without_tags(cl):
    date = datetime(2024, 1, 1)
    plantagenet.Post('Public post', 'content', date).save()
    plantagenet.Post('Secret', 'content', date, is_draft=True).save()
    tagged = plantagenet.Post('Tagged post', 'content', date)
    tagged.tags.append(plantagenet.Tag('untagged'))
    tagged.save()

    response = cl.get('/tags/untagged')

    assert response.status_code == 200
    assert b'(untagged)' in response.data
    assert b'Public post' in response.data
    assert b'Secret' not in response.data
    assert b'Tagged post' not in response.data


def test_get_untagged_shows_draft_to_authenticated(cl, login):
    plantagenet.Post('Secret', 'content', datetime(2024, 1, 1),
                     is_draft=True).save()
    login()

    response = cl.get('/tags/untagged')

    assert response.status_code == 200
    assert b'Secret' in response.data
