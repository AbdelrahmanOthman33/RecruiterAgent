import os
import requests
import time
import json
from datetime import datetime
from requests.exceptions import HTTPError, ConnectionError, Timeout
from agents import function_tool

# Twitter API Bearer token - replace with your own or set environment variable
BEARER_TOKEN = os.environ.get("TWITTER_BEARER_TOKEN", "YOUR_BEARER_TOKEN_HERE")

def make_request(url, headers, params=None, max_retries=3, retry_delay=2):
    """Make a request with rate limiting and retry logic"""
    for attempt in range(max_retries):
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=30)
            resp.raise_for_status()
            time.sleep(1.1)  # Basic rate limiting - stay under 300 requests per 15 min window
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


# === USER INFORMATION FUNCTIONS ===
@function_tool
def get_user_id_from_username(username):
    """Get a user's ID from their username"""
    username = username.lstrip('@')  # Remove @ if present
    url = f"https://api.twitter.com/2/users/by/username/{username}"
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    data = make_request(url, headers)
    return data["data"]["id"]

@function_tool
def get_user_profile(username):
    """Get a user's profile information by username"""
    username = username.lstrip('@')  # Remove @ if present
    url = f"https://api.twitter.com/2/users/by/username/{username}"
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    params = {
        "user.fields": "id,name,username,description,profile_image_url,public_metrics,created_at,verified,location,url"
    }
    data = make_request(url, headers, params)
    return data["data"]

@function_tool
def get_user_stats(username):
    """Get a user's follower count, following count, and tweet count"""
    profile = get_user_profile(username)
    metrics = profile.get("public_metrics", {})
    return {
        "followers_count": metrics.get("followers_count", 0),
        "following_count": metrics.get("following_count", 0),
        "tweet_count": metrics.get("tweet_count", 0),
        "listed_count": metrics.get("listed_count", 0)
    }

@function_tool
def get_user_description(username):
    """Get a user's profile description"""
    profile = get_user_profile(username)
    return profile.get("description", "")

@function_tool
def get_user_creation_date(username):
    """Get the date a user's account was created"""
    profile = get_user_profile(username)
    return profile.get("created_at", "")

@function_tool
def get_user_location(username):
    """Get a user's location"""
    profile = get_user_profile(username)
    return profile.get("location", "")

@function_tool
def is_user_verified(username):
    """Check if a user is verified"""
    profile = get_user_profile(username)
    return profile.get("verified", False)

@function_tool
def get_user_profile_image(username):
    """Get a user's profile image URL"""
    profile = get_user_profile(username)
    return profile.get("profile_image_url", "")


# === TWEET FUNCTIONS ===
@function_tool
def get_user_tweets(user_id, max_results=10, exclude_replies=False, exclude_retweets=False):
    """Get recent tweets for a user by user_id with optional filtering"""
    url = f"https://api.twitter.com/2/users/{user_id}/tweets"
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    
    params = {
        "max_results": min(max_results, 100),  # API max is 100
        "tweet.fields": "id,text,created_at,public_metrics,referenced_tweets,attachments"
    }
    
    if exclude_replies:
        params["exclude"] = "replies"
        
    data = make_request(url, headers, params)
    
    # Filter out retweets if requested
    if exclude_retweets and "data" in data:
        filtered_tweets = []
        for tweet in data.get("data", []):
            referenced = tweet.get("referenced_tweets", [])
            is_retweet = any(ref["type"] == "retweeted" for ref in referenced)
            if not is_retweet:
                filtered_tweets.append(tweet)
        
        return filtered_tweets
    
    return data.get("data", [])

@function_tool
def get_latest_tweet(username):
    """Get the most recent tweet from a user"""
    user_id = get_user_id_from_username(username)
    tweets = get_user_tweets(user_id, max_results=1)
    return tweets[0] if tweets else None

@function_tool
def get_tweet_by_id(tweet_id):
    """Get a single tweet by its ID"""
    url = f"https://api.twitter.com/2/tweets/{tweet_id}"
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    params = {
        "tweet.fields": "id,text,created_at,public_metrics,referenced_tweets,attachments,entities"
    }
    data = make_request(url, headers, params)
    return data.get("data")

@function_tool
def get_tweet_metrics(tweet_id):
    """Get engagement metrics for a tweet (likes, retweets, etc.)"""
    tweet = get_tweet_by_id(tweet_id)
    return tweet.get("public_metrics", {})

@function_tool
def get_tweet_replies(tweet_id, max_results=10):
    """Get replies to a specific tweet using search query"""
    url = f"https://api.twitter.com/2/tweets/search/recent"
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    
    # Search for replies to the specified tweet
    params = {
        "query": f"conversation_id:{tweet_id}",
        "max_results": min(max_results, 100),
        "tweet.fields": "id,text,created_at,public_metrics,in_reply_to_user_id,author_id"
    }
    
    data = make_request(url, headers, params)
    return data.get("data", [])

@function_tool
def get_tweet_url(tweet_id):
    """Generate the URL for a tweet"""
    return f"https://twitter.com/i/web/status/{tweet_id}"

@function_tool
def check_if_retweet(tweet):
    """Check if a tweet is a retweet"""
    referenced = tweet.get("referenced_tweets", [])
    return any(ref["type"] == "retweeted" for ref in referenced)

@function_tool
def check_if_reply(tweet):
    """Check if a tweet is a reply"""
    referenced = tweet.get("referenced_tweets", [])
    return any(ref["type"] == "replied_to" for ref in referenced)

@function_tool
def check_if_quote(tweet):
    """Check if a tweet is a quote tweet"""
    referenced = tweet.get("referenced_tweets", [])
    return any(ref["type"] == "quoted" for ref in referenced)


# === SEARCH FUNCTIONS ===
@function_tool
def search_recent_tweets(query, max_results=10):
    """Search for recent tweets with a specific query"""
    url = f"https://api.twitter.com/2/tweets/search/recent"
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    
    params = {
        "query": query,
        "max_results": min(max_results, 100),
        "tweet.fields": "id,text,created_at,public_metrics,author_id"
    }
    
    data = make_request(url, headers, params)
    return data.get("data", [])

@function_tool
def search_by_hashtag(hashtag, max_results=10):
    """Search for tweets with a specific hashtag"""
    hashtag = hashtag.lstrip('#')  # Remove # if present
    return search_recent_tweets(f"#{hashtag}", max_results)

@function_tool
def search_by_mention(username, max_results=10):
    """Search for tweets mentioning a specific user"""
    username = username.lstrip('@')  # Remove @ if present
    return search_recent_tweets(f"@{username}", max_results)


# === FOLLOWER/FOLLOWING FUNCTIONS ===
@function_tool
def get_user_followers(user_id, max_results=10):
    """Get followers of a user"""
    url = f"https://api.twitter.com/2/users/{user_id}/followers"
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    
    params = {
        "max_results": min(max_results, 100),
        "user.fields": "id,name,username,public_metrics"
    }
    
    data = make_request(url, headers, params)
    return data.get("data", [])

@function_tool
def get_user_following(user_id, max_results=10):
    """Get accounts followed by a user"""
    url = f"https://api.twitter.com/2/users/{user_id}/following"
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    
    params = {
        "max_results": min(max_results, 100),
        "user.fields": "id,name,username,public_metrics"
    }
    
    data = make_request(url, headers, params)
    return data.get("data", [])

@function_tool
def check_if_following(source_username, target_username):
    """Check if source_user follows target_user"""
    source_id = get_user_id_from_username(source_username)
    target_id = get_user_id_from_username(target_username)
    
    following = get_user_following(source_id, max_results=100)
    
    for user in following:
        if user["id"] == target_id:
            return True
    
    return False


# === CONVERSATION & THREAD FUNCTIONS ===
@function_tool
def get_conversation_thread(tweet_id, max_results=20):
    """Get a conversation thread based on a tweet ID"""
    tweet = get_tweet_by_id(tweet_id)
    if not tweet:
        return []
    
    # Get the conversation ID
    url = f"https://api.twitter.com/2/tweets/search/recent"
    headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}
    
    params = {
        "query": f"conversation_id:{tweet_id}",
        "max_results": min(max_results, 100),
        "tweet.fields": "id,text,created_at,public_metrics,in_reply_to_user_id,author_id",
        "expansions": "in_reply_to_user_id,author_id",
        "user.fields": "id,name,username"
    }
    
    data = make_request(url, headers, params)
    
    # Include the original tweet
    thread = [tweet]
    
    # Add replies from the search
    thread.extend(data.get("data", []))
    
    # Sort by created_at
    thread.sort(key=lambda t: t["created_at"])
    
    return thread


# === UTILITY FUNCTIONS ===
@function_tool
def extract_hashtags(tweet):
    """Extract hashtags from a tweet"""
    hashtags = []
    
    if "entities" in tweet and "hashtags" in tweet["entities"]:
        for hashtag in tweet["entities"]["hashtags"]:
            hashtags.append(hashtag["tag"])
    
    return hashtags

@function_tool
def extract_mentions(tweet):
    """Extract user mentions from a tweet"""
    mentions = []
    
    if "entities" in tweet and "mentions" in tweet["entities"]:
        for mention in tweet["entities"]["mentions"]:
            mentions.append(mention["username"])
    
    return mentions

@function_tool
def extract_urls(tweet):
    """Extract URLs from a tweet"""
    urls = []
    
    if "entities" in tweet and "urls" in tweet["entities"]:
        for url in tweet["entities"]["urls"]:
            expanded_url = url.get("expanded_url", url.get("url", ""))
            urls.append(expanded_url)
    
    return urls

@function_tool
def save_user_profile_to_json(username, filename=None):
    """Save a user's profile to a JSON file"""
    profile = get_user_profile(username)
    
    if filename is None:
        filename = f"profile_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)
    
    return filename

@function_tool
def save_user_tweets_to_json(username, max_results=100, filename=None):
    """Save a user's tweets to a JSON file"""
    user_id = get_user_id_from_username(username)
    tweets = get_user_tweets(user_id, max_results=max_results)
    
    if filename is None:
        filename = f"tweets_{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(tweets, f, indent=2, ensure_ascii=False)
    
    return filename

@function_tool
def format_tweet_for_display(tweet):
    """Format a tweet for readable display"""
    metrics = tweet.get("public_metrics", {})
    
    # Get tweet type
    tweet_type = "Tweet"
    if check_if_retweet(tweet):
        tweet_type = "Retweet"
    elif check_if_reply(tweet):
        tweet_type = "Reply"
    elif check_if_quote(tweet):
        tweet_type = "Quote Tweet"
    
    # Format the output
    output = [
        f"--- {tweet_type} ---",
        f"ID: {tweet.get('id')}",
        f"Created: {tweet.get('created_at')}",
        f"Text: {tweet.get('text')}",
        f"Likes: {metrics.get('like_count', 0)}",
        f"Retweets: {metrics.get('retweet_count', 0)}",
        f"Replies: {metrics.get('reply_count', 0)}",
        f"URL: {get_tweet_url(tweet.get('id'))}"
    ]
    
    return "\n".join(output)

@function_tool
def format_user_profile_for_display(profile):
    """Format a user profile for readable display"""
    metrics = profile.get("public_metrics", {})
    
    # Format the output
    output = [
        f"=== User Profile: @{profile.get('username')} ===",
        f"Name: {profile.get('name')}",
        f"ID: {profile.get('id')}",
        f"Description: {profile.get('description', 'No description')}",
        f"Location: {profile.get('location', 'Not specified')}",
        f"Verified: {'Yes' if profile.get('verified') else 'No'}",
        f"Followers: {metrics.get('followers_count', 0)}",
        f"Following: {metrics.get('following_count', 0)}",
        f"Tweets: {metrics.get('tweet_count', 0)}",
        f"Created: {profile.get('created_at')}",
        f"Profile URL: https://twitter.com/{profile.get('username')}"
    ]
    
    return "\n".join(output)


# Example usage
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python twitter_utils.py <username>")
        sys.exit(1)
    
    username = sys.argv[1].lstrip('@')
    
    try:
        # Get and display user profile
        profile = get_user_profile(username)
        print(format_user_profile_for_display(profile))
        
        # Get and display recent tweets
        user_id = profile["id"]
        print(f"\nRecent tweets for @{username}:")
        tweets = get_user_tweets(user_id, max_results=5)
        
        for i, tweet in enumerate(tweets, 1):
            print(f"\n{i}. {format_tweet_for_display(tweet)}")
            
    except Exception as e:
        print(f"Error: {str(e)}")