from datetime import datetime

import plantagenet
from plantagenet import app


def test_list_tags_returns_200(cl):
    # when
    response = cl.get('/tags')

    # then
    assert response.status_code == 200


def test_list_tags_shows_tag_with_published_post(cl):
    # given a tag with one published post
    tag = plantagenet.Tag('mytag')
    post = plantagenet.Post('title', 'content', datetime(2017, 1, 1))
    post.tags.append(tag)
    app.db.session.add(post)
    app.db.session.commit()

    # when an unauthenticated user visits /tags
    response = cl.get('/tags')

    # then the tag is visible
    assert b'mytag' in response.data
    assert b'(untagged)' not in response.data


def test_list_tags_hides_tag_with_only_draft_posts(cl):
    # given a tag whose only post is a draft
    tag = plantagenet.Tag('drafttag')
    post = plantagenet.Post('title', 'content', datetime(2017, 1, 1),
                            is_draft=True)
    post.tags.append(tag)
    app.db.session.add(post)
    app.db.session.commit()

    # when an unauthenticated user visits /tags
    response = cl.get('/tags')

    # then the tag is not visible
    assert b'drafttag' not in response.data


def test_list_tags_authenticated_shows_tag_with_only_draft_posts(cl, login):
    # given a tag whose only post is a draft
    tag = plantagenet.Tag('drafttag')
    post = plantagenet.Post('title', 'content', datetime(2017, 1, 1),
                            is_draft=True)
    post.tags.append(tag)
    app.db.session.add(post)
    app.db.session.commit()

    # when an authenticated user visits /tags
    login()
    response = cl.get('/tags')

    # then the tag is visible
    assert b'drafttag' in response.data


def test_list_tags_links_to_untagged_posts(cl):
    date = datetime(2024, 1, 1)
    plantagenet.Post('First', 'content', date).save()
    plantagenet.Post('Second', 'content', date).save()
    plantagenet.Post('Draft', 'content', date, is_draft=True).save()
    tagged = plantagenet.Post('Tagged', 'content', date)
    tagged.tags.append(plantagenet.Tag('python'))
    tagged.save()

    response = cl.get('/tags')

    assert b'href="/tags/untagged"' in response.data
    assert b'(untagged) <small>- 2 posts' in response.data
    assert b'python' in response.data


def test_list_tags_hides_untagged_when_only_drafts(cl):
    plantagenet.Post('Secret', 'content', datetime(2024, 1, 1),
                     is_draft=True).save()

    response = cl.get('/tags')

    assert b'(untagged)' not in response.data
    assert b'No tags found' in response.data


def test_list_tags_authenticated_counts_untagged_drafts(cl, login):
    plantagenet.Post('Secret', 'content', datetime(2024, 1, 1),
                     is_draft=True).save()
    login()

    response = cl.get('/tags')

    assert b'(untagged) <small>- 1 post</small>' in response.data
    assert b'No tags found' not in response.data
