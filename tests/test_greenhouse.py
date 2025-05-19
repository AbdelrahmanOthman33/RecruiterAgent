import json

import responses

from tools.greenhouse import (
    get_jobs,
    get_job,
    list_candidates,
    create_candidate,
    schedule_interview,
    create_job_post,
    list_prospects,
    list_applications,
)

API_BASE = 'https://harvest.greenhouse.io/v1'


def _mock_auth(request):
    auth = request.headers.get('Authorization')
    assert auth.startswith('Basic ')


def test_get_jobs():
    with responses.RequestsMock(assert_all_requests_are_fired=True) as rsps:
        rsps.add_callback(
            responses.GET,
            f'{API_BASE}/jobs',
            callback=lambda request: (
                200,
                {},
                json.dumps([{'id': 1, 'name': 'Engineer'}])
            ),
        )
        assert get_jobs()[0]['name'] == 'Engineer'


def test_get_job():
    with responses.RequestsMock(assert_all_requests_are_fired=True) as rsps:
        rsps.add_callback(
            responses.GET,
            f'{API_BASE}/jobs/1',
            callback=lambda request: (
                200,
                {},
                json.dumps({'id': 1, 'name': 'Engineer'})
            ),
        )
        data = get_job(1)
        assert data['id'] == 1


def test_list_candidates():
    with responses.RequestsMock(assert_all_requests_are_fired=True) as rsps:
        rsps.add_callback(
            responses.GET,
            f'{API_BASE}/candidates',
            callback=lambda request: (
                200,
                {},
                json.dumps([{'id': 42, 'first_name': 'Alice'}])
            ),
        )
        assert list_candidates()[0]['first_name'] == 'Alice'


def test_create_candidate():
    payload = {'first_name': 'Bob'}
    with responses.RequestsMock(assert_all_requests_are_fired=True) as rsps:
        def cb(request):
            assert json.loads(request.body) == payload
            return (201, {}, json.dumps({'id': 99}))

        rsps.add_callback(responses.POST, f'{API_BASE}/candidates', callback=cb)
        assert create_candidate(payload)['id'] == 99


def test_schedule_interview():
    payload = {'candidate_id': 99}
    with responses.RequestsMock(assert_all_requests_are_fired=True) as rsps:
        def cb(request):
            assert json.loads(request.body) == payload
            return (201, {}, json.dumps({'id': 1}))

        rsps.add_callback(responses.POST, f'{API_BASE}/scheduled_interviews', callback=cb)
        assert schedule_interview(payload)['id'] == 1


def test_create_job_post():
    payload = {'title': 'New Role'}
    with responses.RequestsMock(assert_all_requests_are_fired=True) as rsps:
        def cb(request):
            assert json.loads(request.body) == payload
            return (201, {}, json.dumps({'id': 123}))

        rsps.add_callback(
            responses.POST,
            f'{API_BASE}/jobs/1/job_posts',
            callback=cb,
        )
        assert create_job_post(1, payload)['id'] == 123


def test_list_prospects():
    with responses.RequestsMock(assert_all_requests_are_fired=True) as rsps:
        rsps.add_callback(
            responses.GET,
            f'{API_BASE}/prospects',
            callback=lambda request: (
                200,
                {},
                json.dumps([{'id': 7, 'first_name': 'Jane'}])
            ),
        )
        assert list_prospects()[0]['first_name'] == 'Jane'


def test_list_applications():
    with responses.RequestsMock(assert_all_requests_are_fired=True) as rsps:
        rsps.add_callback(
            responses.GET,
            f'{API_BASE}/applications',
            callback=lambda request: (
                200,
                {},
                json.dumps([{'id': 5, 'candidate_id': 42}])
            ),
        )
        assert list_applications()[0]['candidate_id'] == 42
