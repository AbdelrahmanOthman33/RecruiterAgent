import os
import requests
import time
import json
from datetime import datetime
from requests.exceptions import HTTPError, ConnectionError, Timeout
from agents import function_tool

# LinkedIn API access tokens
# You need to register an app at https://www.linkedin.com/developers/
# Then get your tokens from there
ACCESS_TOKEN = os.environ.get("LINKEDIN_ACCESS_TOKEN", "YOUR_ACCESS_TOKEN_HERE")
CLIENT_ID = os.environ.get("LINKEDIN_CLIENT_ID", "YOUR_CLIENT_ID_HERE")
CLIENT_SECRET = os.environ.get("LINKEDIN_CLIENT_SECRET", "YOUR_CLIENT_SECRET_HERE")

# Base URL for LinkedIn API v2
API_BASE_URL = "https://api.linkedin.com/v2"


def make_request(url, headers, params=None, method="GET", data=None, max_retries=3, retry_delay=2):
    """Make a request with rate limiting and retry logic"""
    for attempt in range(max_retries):
        try:
            if method.upper() == "GET":
                resp = requests.get(url, headers=headers, params=params, timeout=30)
            elif method.upper() == "POST":
                resp = requests.post(url, headers=headers, params=params, json=data, timeout=30)
            elif method.upper() == "PUT":
                resp = requests.put(url, headers=headers, params=params, json=data, timeout=30)
            elif method.upper() == "DELETE":
                resp = requests.delete(url, headers=headers, params=params, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            resp.raise_for_status()
            time.sleep(1)  # Basic rate limiting
            
            # Return empty dict for 204 No Content
            if resp.status_code == 204:
                return {}
                
            return resp.json()
        except HTTPError as e:
            if e.response.status_code == 429:  # Rate limit exceeded
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                    print(f"Rate limit hit. Waiting {wait_time} seconds...")
                    time.sleep(wait_time)
                    continue
            print(f"HTTP Error: {e.response.status_code} - {str(e)}")
            raise
        except (ConnectionError, Timeout) as e:
            if attempt < max_retries - 1:
                wait_time = retry_delay * (2 ** attempt)
                print(f"Connection error: {str(e)}. Retrying in {wait_time}s")
                time.sleep(wait_time)
                continue
            print(f"Connection failed after {max_retries} retries: {str(e)}")
            raise
    raise Exception("Max retries exceeded")


def get_auth_headers():
    """Get default authorization headers for LinkedIn API requests"""
    return {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "X-Restli-Protocol-Version": "2.0.0",
        "Content-Type": "application/json"
    }


# === AUTHENTICATION FUNCTIONS ===
@function_tool
def refresh_access_token(refresh_token):
    """Refresh the access token using the refresh token"""
    url = "https://www.linkedin.com/oauth/v2/accessToken"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET
    }
    
    resp = requests.post(url, headers=headers, data=data, timeout=30)
    resp.raise_for_status()
    
    token_data = resp.json()
    # Update the global token with the new one
    global ACCESS_TOKEN
    ACCESS_TOKEN = token_data["access_token"]
    
    return token_data

@function_tool
def get_authorization_url(redirect_uri, scope=None):
    """Generate the URL for user authorization"""
    if scope is None:
        scope = "r_liteprofile r_emailaddress w_member_social"
    
    auth_url = (
        "https://www.linkedin.com/oauth/v2/authorization"
        f"?response_type=code"
        f"&client_id={CLIENT_ID}"
        f"&redirect_uri={redirect_uri}"
        f"&scope={scope}"
        f"&state={int(time.time())}"  # Simple state to prevent CSRF
    )
    
    return auth_url

@function_tool
def exchange_code_for_token(code, redirect_uri):
    """Exchange the authorization code for an access token"""
    url = "https://www.linkedin.com/oauth/v2/accessToken"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET
    }
    
    resp = requests.post(url, headers=headers, data=data, timeout=30)
    resp.raise_for_status()
    
    token_data = resp.json()
    # Update the global token with the new one
    global ACCESS_TOKEN
    ACCESS_TOKEN = token_data["access_token"]
    
    return token_data


# === PROFILE FUNCTIONS ===
@function_tool
def get_my_profile():
    """Get the current user's profile (me endpoint)"""
    url = f"{API_BASE_URL}/me"
    headers = get_auth_headers()
    
    return make_request(url, headers)

@function_tool
def get_user_profile(user_id):
    """Get a user's profile by ID"""
    url = f"{API_BASE_URL}/people/{user_id}"
    headers = get_auth_headers()
    params = {
        "projection": "(id,firstName,lastName,profilePicture,headline,vanityName,publicIdentifier)"
    }
    
    return make_request(url, headers, params)

@function_tool
def get_profile_by_vanity_name(vanity_name):
    """Get a user's profile using their vanity name (from URL)"""
    url = f"{API_BASE_URL}/people/vanityName={vanity_name}"
    headers = get_auth_headers()
    
    return make_request(url, headers)

@function_tool
def get_full_profile_details(user_id):
    """Get comprehensive profile details for a user"""
    url = f"{API_BASE_URL}/people/{user_id}"
    headers = get_auth_headers()
    params = {
        "projection": "(id,firstName,lastName,maidenName,profilePicture,headline,summary,industryName,vanityName,publicIdentifier,locationName,geoCountryName,geoLocationName,positions,educations,skills,languages,certifications,honors,volunteer,courseWork)"
    }
    
    return make_request(url, headers, params)

@function_tool
def get_profile_picture(user_id):
    """Get a user's profile picture URL"""
    profile = get_user_profile(user_id)
    
    if "profilePicture" in profile and "displayImage" in profile["profilePicture"]:
        display_image = profile["profilePicture"]["displayImage"]
        
        if "elements" in display_image and display_image["elements"]:
            # Get the highest resolution image available
            elements = display_image["elements"]
            elements.sort(key=lambda x: x.get("width", 0) * x.get("height", 0), reverse=True)
            
            if elements and "identifiers" in elements[0]:
                identifiers = elements[0]["identifiers"]
                if identifiers:
                    return identifiers[0]["identifier"]
    
    return None

@function_tool
def get_profile_headline(user_id):
    """Get a user's headline"""
    profile = get_user_profile(user_id)
    return profile.get("headline", "")


# === CONNECTION FUNCTIONS ===
@function_tool
def get_my_connections(start=0, count=50):
    """Get the current user's connections"""
    url = f"{API_BASE_URL}/connections"
    headers = get_auth_headers()
    params = {
        "start": start,
        "count": min(count, 100),  # LinkedIn API usually limits to 100 per request
        "q": "viewer"
    }
    
    return make_request(url, headers, params)

@function_tool
def check_connection(user_id):
    """Check if the current user is connected with the specified user"""
    connections = get_my_connections()
    elements = connections.get("elements", [])
    
    for connection in elements:
        if connection.get("miniProfile", {}).get("id") == user_id:
            return True
    
    return False

@function_tool
def get_mutual_connections(user_id, start=0, count=10):
    """Get mutual connections with another user"""
    url = f"{API_BASE_URL}/people/{user_id}/mutual-connections"
    headers = get_auth_headers()
    params = {
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)


# === COMPANY FUNCTIONS ===
@function_tool
def get_company_info(company_id):
    """Get information about a company by ID"""
    url = f"{API_BASE_URL}/organizations/{company_id}"
    headers = get_auth_headers()
    
    return make_request(url, headers)

@function_tool
def search_companies(keywords, start=0, count=10):
    """Search for companies by keywords"""
    url = f"{API_BASE_URL}/search/companies"
    headers = get_auth_headers()
    params = {
        "keywords": keywords,
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)

@function_tool
def get_company_updates(company_id, start=0, count=10):
    """Get recent updates from a company"""
    url = f"{API_BASE_URL}/organizations/{company_id}/updates"
    headers = get_auth_headers()
    params = {
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)

@function_tool
def follow_company(company_id):
    """Follow a company"""
    url = f"{API_BASE_URL}/follows/organizations"
    headers = get_auth_headers()
    data = {
        "organizationId": company_id
    }
    
    return make_request(url, headers, method="POST", data=data)

@function_tool
def get_followed_companies(start=0, count=10):
    """Get companies followed by the current user"""
    url = f"{API_BASE_URL}/follows/organizations?q=follower"
    headers = get_auth_headers()
    params = {
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)


# === JOB FUNCTIONS ===
@function_tool
def search_jobs(keywords, location=None, start=0, count=10):
    """Search for jobs by keywords and optional location"""
    url = f"{API_BASE_URL}/job-search"
    headers = get_auth_headers()
    params = {
        "keywords": keywords,
        "start": start,
        "count": min(count, 50)
    }
    
    if location:
        params["location"] = location
    
    return make_request(url, headers, params)

@function_tool
def get_job_details(job_id):
    """Get details about a specific job posting"""
    url = f"{API_BASE_URL}/jobs/{job_id}"
    headers = get_auth_headers()
    
    return make_request(url, headers)

@function_tool
def get_job_recommendations(start=0, count=10):
    """Get job recommendations for the current user"""
    url = f"{API_BASE_URL}/job-recommendations"
    headers = get_auth_headers()
    params = {
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)


# === POST AND CONTENT FUNCTIONS ===
@function_tool
def create_text_post(text, visibility="PUBLIC"):
    """Create a simple text post on LinkedIn"""
    url = f"{API_BASE_URL}/posts"
    headers = get_auth_headers()
    
    data = {
        "author": f"urn:li:person:{get_my_profile()['id']}",
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {
                    "text": text
                },
                "shareMediaCategory": "NONE"
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": visibility
        }
    }
    
    return make_request(url, headers, method="POST", data=data)

@function_tool
def create_article_post(text, article_url, title=None, description=None, thumbnail_url=None, visibility="PUBLIC"):
    """Share an article with commentary on LinkedIn"""
    url = f"{API_BASE_URL}/posts"
    headers = get_auth_headers()
    
    # Prepare the article media
    article_media = {
        "status": "READY",
        "originalUrl": article_url
    }
    
    if title:
        article_media["title"] = title
    
    if description:
        article_media["description"] = {
            "text": description
        }
    
    if thumbnail_url:
        article_media["thumbnails"] = [
            {
                "url": thumbnail_url
            }
        ]
    
    data = {
        "author": f"urn:li:person:{get_my_profile()['id']}",
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {
                    "text": text
                },
                "shareMediaCategory": "ARTICLE",
                "media": [article_media]
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": visibility
        }
    }
    
    return make_request(url, headers, method="POST", data=data)

@function_tool
def get_user_posts(user_id, start=0, count=10):
    """Get posts created by a specific user"""
    url = f"{API_BASE_URL}/posts"
    headers = get_auth_headers()
    params = {
        "author": f"urn:li:person:{user_id}",
        "q": "author",
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)

@function_tool
def get_post_by_id(post_id):
    """Get details of a specific post"""
    url = f"{API_BASE_URL}/posts/{post_id}"
    headers = get_auth_headers()
    
    return make_request(url, headers)

@function_tool
def get_post_analytics(post_id):
    """Get analytics data for a post that you created"""
    url = f"{API_BASE_URL}/posts/{post_id}/analytics"
    headers = get_auth_headers()
    
    return make_request(url, headers)


# === MESSAGING FUNCTIONS ===
@function_tool
def send_message(recipient_id, message_body, subject=None):
    """Send a message to a connection"""
    url = f"{API_BASE_URL}/messaging/conversations"
    headers = get_auth_headers()
    
    data = {
        "recipients": [
            f"urn:li:person:{recipient_id}"
        ],
        "body": message_body
    }
    
    if subject:
        data["subject"] = subject
    
    return make_request(url, headers, method="POST", data=data)

@function_tool
def get_conversations(start=0, count=20):
    """Get the current user's message conversations"""
    url = f"{API_BASE_URL}/messaging/conversations"
    headers = get_auth_headers()
    params = {
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)

@function_tool
def get_conversation_messages(conversation_id, start=0, count=20):
    """Get messages from a specific conversation"""
    url = f"{API_BASE_URL}/messaging/conversations/{conversation_id}/events"
    headers = get_auth_headers()
    params = {
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)


# === INVITATION FUNCTIONS ===
@function_tool
def send_invitation(recipient_email, recipient_first_name, recipient_last_name, message=None):
    """Send a connection invitation by email"""
    url = f"{API_BASE_URL}/invitations"
    headers = get_auth_headers()
    
    data = {
        "invitee": {
            "com.linkedin.voyager.growth.invitation.InviteeProfile": {
                "profileId": "ACoAAA"  # This will be filled in by LinkedIn
            }
        },
        "emailAddress": recipient_email,
        "firstName": recipient_first_name,
        "lastName": recipient_last_name
    }
    
    if message:
        data["message"] = {
            "com.linkedin.voyager.growth.invitation.InvitationMessage": {
                "body": message
            }
        }
    
    return make_request(url, headers, method="POST", data=data)

@function_tool
def send_invitation_by_id(recipient_id, message=None):
    """Send a connection invitation to a user by their ID"""
    url = f"{API_BASE_URL}/invitations"
    headers = get_auth_headers()
    
    data = {
        "invitee": {
            "com.linkedin.voyager.growth.invitation.InviteeProfile": {
                "profileId": recipient_id
            }
        }
    }
    
    if message:
        data["message"] = {
            "com.linkedin.voyager.growth.invitation.InvitationMessage": {
                "body": message
            }
        }
    
    return make_request(url, headers, method="POST", data=data)

@function_tool
def get_pending_invitations(start=0, count=20):
    """Get pending invitations (received and sent)"""
    url = f"{API_BASE_URL}/relationships/invitations"
    headers = get_auth_headers()
    params = {
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)

@function_tool
def accept_invitation(invitation_id):
    """Accept a connection invitation"""
    url = f"{API_BASE_URL}/relationships/invitations/{invitation_id}"
    headers = get_auth_headers()
    data = {
        "action": "ACCEPT"
    }
    
    return make_request(url, headers, method="PUT", data=data)

@function_tool
def ignore_invitation(invitation_id):
    """Ignore a connection invitation"""
    url = f"{API_BASE_URL}/relationships/invitations/{invitation_id}"
    headers = get_auth_headers()
    data = {
        "action": "IGNORE"
    }
    
    return make_request(url, headers, method="PUT", data=data)


# === RECOMMENDATION FUNCTIONS ===
@function_tool
def get_received_recommendations(start=0, count=10):
    """Get recommendations received by the current user"""
    url = f"{API_BASE_URL}/recommendations-received"
    headers = get_auth_headers()
    params = {
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)

@function_tool
def get_given_recommendations(start=0, count=10):
    """Get recommendations given by the current user"""
    url = f"{API_BASE_URL}/recommendations-given"
    headers = get_auth_headers()
    params = {
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)

@function_tool
def request_recommendation(recipient_id, message):
    """Request a recommendation from a connection"""
    url = f"{API_BASE_URL}/recommendation-requests"
    headers = get_auth_headers()
    
    data = {
        "recipientId": recipient_id,
        "message": message
    }
    
    return make_request(url, headers, method="POST", data=data)


# === COMMENT AND REACTION FUNCTIONS ===
@function_tool
def add_comment(post_id, comment_text):
    """Add a comment to a post"""
    url = f"{API_BASE_URL}/comments"
    headers = get_auth_headers()
    
    data = {
        "actor": f"urn:li:person:{get_my_profile()['id']}",
        "object": f"urn:li:post:{post_id}",
        "message": {
            "text": comment_text
        }
    }
    
    return make_request(url, headers, method="POST", data=data)

@function_tool
def get_post_comments(post_id, start=0, count=10):
    """Get comments on a post"""
    url = f"{API_BASE_URL}/comments"
    headers = get_auth_headers()
    params = {
        "object": f"urn:li:post:{post_id}",
        "q": "object",
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)

@function_tool
def add_like(post_id):
    """Like a post"""
    url = f"{API_BASE_URL}/reactions"
    headers = get_auth_headers()
    
    data = {
        "actor": f"urn:li:person:{get_my_profile()['id']}",
        "object": f"urn:li:post:{post_id}",
        "type": "LIKE"
    }
    
    return make_request(url, headers, method="POST", data=data)

@function_tool
def remove_like(reaction_id):
    """Remove a like from a post"""
    url = f"{API_BASE_URL}/reactions/{reaction_id}"
    headers = get_auth_headers()
    
    return make_request(url, headers, method="DELETE")

@function_tool
def get_post_likes(post_id, start=0, count=10):
    """Get users who liked a post"""
    url = f"{API_BASE_URL}/reactions"
    headers = get_auth_headers()
    params = {
        "object": f"urn:li:post:{post_id}",
        "q": "object",
        "start": start,
        "count": min(count, 50)
    }
    
    return make_request(url, headers, params)


# === UTILITY FUNCTIONS ===
@function_tool
def format_profile_for_display(profile):
    """Format a LinkedIn profile for readable display"""
    # Extract the first and last name from the localized structure
    first_name = profile.get("firstName", {}).get("localized", {}).get("en_US", "")
    last_name = profile.get("lastName", {}).get("localized", {}).get("en_US", "")
    
    # Get the headline
    headline = profile.get("headline", {}).get("localized", {}).get("en_US", "")
    
    # Get the profile URL
    vanity_name = profile.get("vanityName", "")
    profile_url = f"https://www.linkedin.com/in/{vanity_name}" if vanity_name else ""
    
    # Format the output
    output = [
        f"=== LinkedIn Profile: {first_name} {last_name} ===",
        f"Headline: {headline}",
        f"Profile URL: {profile_url}"
    ]
    
    return "\n".join(output)

@function_tool
def format_job_for_display(job):
    """Format a LinkedIn job posting for readable display"""
    job_title = job.get("title", {}).get("text", "")
    company_name = job.get("companyDetails", {}).get("company", {}).get("name", "")
    location = job.get("formattedLocation", "")
    description = job.get("description", {}).get("text", "")
    
    # Format the output
    output = [
        f"=== Job: {job_title} ===",
        f"Company: {company_name}",
        f"Location: {location}",
        f"Description: {description[:200]}..." if len(description) > 200 else f"Description: {description}"
    ]
    
    return "\n".join(output)

@function_tool
def save_profile_to_json(profile, filename=None):
    """Save a LinkedIn profile to a JSON file"""
    if filename is None:
        first_name = profile.get("firstName", {}).get("localized", {}).get("en_US", "unknown")
        last_name = profile.get("lastName", {}).get("localized", {}).get("en_US", "unknown")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"linkedin_profile_{first_name}_{last_name}_{timestamp}.json"
    
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)
    
    return filename

@function_tool
def extract_skills_from_profile(profile):
    """Extract skills from a LinkedIn profile"""
    skills = []
    
    if "skills" in profile and "elements" in profile["skills"]:
        for skill in profile["skills"]["elements"]:
            if "skill" in skill and "name" in skill["skill"]:
                skills.append(skill["skill"]["name"])
    
    return skills

@function_tool
def extract_positions_from_profile(profile):
    """Extract work experience from a LinkedIn profile"""
    positions = []
    
    if "positions" in profile and "elements" in profile["positions"]:
        for position in profile["positions"]["elements"]:
            position_data = {}
            
            if "title" in position:
                position_data["title"] = position["title"]
            
            if "companyName" in position:
                position_data["company"] = position["companyName"]
            
            if "dateRange" in position:
                position_data["start_date"] = position["dateRange"].get("start", {})
                position_data["end_date"] = position["dateRange"].get("end", {})
            
            if "description" in position:
                position_data["description"] = position["description"]
            
            positions.append(position_data)
    
    return positions

@function_tool
def extract_education_from_profile(profile):
    """Extract education from a LinkedIn profile"""
    education = []
    
    if "educations" in profile and "elements" in profile["educations"]:
        for edu in profile["educations"]["elements"]:
            edu_data = {}
            
            if "schoolName" in edu:
                edu_data["school"] = edu["schoolName"]
            
            if "degreeName" in edu:
                edu_data["degree"] = edu["degreeName"]
            
            if "fieldOfStudy" in edu:
                edu_data["field"] = edu["fieldOfStudy"]
            
            if "dateRange" in edu:
                edu_data["start_date"] = edu["dateRange"].get("start", {})
                edu_data["end_date"] = edu["dateRange"].get("end", {})
            
            education.append(edu_data)
    
    return education


# Example usage
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python linkedin_utils.py <profile_id_or_vanity_name>")
        sys.exit(1)
    
    identifier = sys.argv[1]
    
    try:
        # Try to load as vanity name first
        try:
            profile = get_profile_by_vanity_name(identifier)
        except HTTPError:
            # If that fails, try as a direct ID
            profile = get_user_profile(identifier)
        
        print(format_profile_for_display(profile))
        
        # Get user's recent posts
        user_id = profile["id"]
        posts = get_user_posts(user_id, count=3)
        
        if "elements" in posts and posts["elements"]:
            print("\nRecent posts:")
            for i, post in enumerate(posts["elements"], 1):
                print(f"\n{i}. Post created at: {post.get('created', {}).get('time', '')}")
                if "text" in post:
                    print(f"Content: {post['text']['text'][:100]}...")
        else:
            print("\nNo recent posts found")
            
    except Exception as e:
        print(f"Error: {str(e)}")