# app.py
from flask import Flask, request, jsonify, render_template
import requests
import pandas as pd
from datetime import datetime, timedelta, timezone
import isodate
import re
import time

app = Flask(__name__)

# =======================================================================
# TẤT CẢ CÁC HÀM HỖ TRỢ TỪ FILE V3 CỦA BẠN ĐƯỢC DÁN VÀO ĐÂY
# Tôi đã thêm tham số "api_key" vào các hàm cần gọi API
# =======================================================================

def get_channel_id(identifier, api_key):
    identifier = identifier.strip()
    if identifier.startswith('UC') and len(identifier) == 24:
        return identifier
    
    patterns = [
        r'(?:youtube\\.com|youtu\\.be)\\/(?:channel|c)\\/([a-zA-Z0-9_-]+)',
        r'(?:youtube\\.com|youtu\\.be)\\/@([a-zA-Z0-9_.-]+)'
    ]
    handle = None
    for pattern in patterns:
        match = re.search(pattern, identifier)
        if match:
            handle = match.group(1)
            break
    
    if not handle:
        handle = identifier
        
    search_url = f"https://www.googleapis.com/youtube/v3/search?part=id&q={handle}&type=channel&key={api_key}"
    response = requests.get(search_url)
    if response.status_code == 200:
        data = response.json()
        if data.get('items'):
            return data['items'][0]['id']['channelId']
    return None

def parse_duration(duration_str):
    if not duration_str: return 0
    duration = isodate.parse_duration(duration_str)
    return round(duration.total_seconds() / 60, 2)

def get_stats_for_last_30_days(channel_id, api_key):
    all_video_ids = []
    total_views = 0
    thirty_days_ago = (datetime.utcnow() - timedelta(days=30)).isoformat("T") + "Z"
    next_page_token = None
    
    while True:
        search_url = (f"https://www.googleapis.com/youtube/v3/search?part=id&channelId={channel_id}"
                      f"&publishedAfter={thirty_days_ago}&type=video&maxResults=50&key={api_key}")
        if next_page_token:
            search_url += f"&pageToken={next_page_token}"
        
        search_response = requests.get(search_url)
        if search_response.status_code != 200:
            break
        
        search_data = search_response.json()
        video_ids_on_page = [item['id']['videoId'] for item in search_data.get('items', [])]
        all_video_ids.extend(video_ids_on_page)
        next_page_token = search_data.get('nextPageToken')
        if not next_page_token:
            break
            
    if all_video_ids:
        for i in range(0, len(all_video_ids), 50):
            batch_ids = all_video_ids[i:i+50]
            videos_url = f"https://www.googleapis.com/youtube/v3/videos?part=statistics&id={','.join(batch_ids)}&key={api_key}"
            videos_response = requests.get(videos_url)
            if videos_response.status_code == 200:
                videos_data = videos_response.json()
                for item in videos_data.get('items', []):
                    total_views += int(item.get('statistics', {}).get('viewCount', 0))
                    
    return len(all_video_ids), total_views

def get_channel_and_video_data(channel_id, api_key):
    # 1. LẤY DỮ LIỆU KÊNH
    channel_stats_url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&id={channel_id}&key={api_key}"
    response = requests.get(channel_stats_url)
    if response.status_code != 200 or not response.json().get('items'):
        return None, []

    channel_data = response.json()['items'][0]
    snippet = channel_data.get('snippet', {})
    stats = channel_data.get('statistics', {})

    # 2. LẤY DỮ LIỆU 30 NGÀY
    uploads_last_30_days, total_views_last_30_days = get_stats_for_last_30_days(channel_id, api_key)

    # 3. TỔNG HỢP DỮ LIỆU KÊNH
    subscribers = int(stats.get('subscriberCount', 0))
    total_videos = int(stats.get('videoCount', 0))
    total_views = int(stats.get('viewCount', 0))
    creation_date_str = snippet.get('publishedAt').replace('Z', '')
    creation_date = datetime.fromisoformat(creation_date_str)

    channel_info = {
        'Channel Name': snippet.get('title'),
        'Channel Link': f"https://www.youtube.com/channel/{channel_id}",
        'Channel Tags': snippet.get('customUrl', 'Không có'),
        'Channel Description': snippet.get('description'),
        'Subscribers': subscribers,
        'Total Views': total_views,
        'Total Videos': total_videos,
        'Video uploads in last 30 days': uploads_last_30_days,
        'Total Views in Last 30 Days': total_views_last_30_days,
        'Views Per Sub': round(total_views / subscribers, 2) if subscribers > 0 else 0,
        'Country': snippet.get('country', 'Không rõ'),
        'Channel Creation Date': creation_date.strftime('%Y-%m-%d'),
        'Channel Age (Months)': round((datetime.now() - creation_date).days / 30.44)
    }

    # 4. TÌM TOP 15 VIDEO
    three_months_ago = (datetime.utcnow() - timedelta(days=90)).isoformat("T") + "Z"
    search_url = (f"https://www.googleapis.com/youtube/v3/search?part=snippet&channelId={channel_id}"
                  f"&order=viewCount&type=video&publishedAfter={three_months_ago}&maxResults=15&key={api_key}")

    search_response = requests.get(search_url)
    search_items = search_response.json().get('items', [])

    if not search_items:
        return channel_info, []

    video_ids = [item['id']['videoId'] for item in search_items]
    videos_url = f"https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails&id={','.join(video_ids)}&key={api_key}"
    videos_response = requests.get(videos_url)
    video_details = videos_response.json().get('items', [])

    # 5. TỔNG HỢP DỮ LIỆU VIDEO
    videos_list = []
    now_utc = datetime.now(timezone.utc)

    for i, video in enumerate(video_details):
        vid_snippet = video.get('snippet', {})
        vid_stats = video.get('statistics', {})
        vid_content = video.get('contentDetails', {})
        published_at = datetime.fromisoformat(vid_snippet.get('publishedAt').replace('Z', '+00:00'))
        hours_since_published = (now_utc - published_at).total_seconds() / 3600
        views = int(vid_stats.get('viewCount', 0))

        videos_list.append({
            'Channel Name': channel_info['Channel Name'],
            'Tổng Sub Kênh': subscribers,
            'Tổng Video Kênh': total_videos,
            'View 30 Ngày Của Kênh': total_views_last_30_days,
            'Phân loại top video': f"Top {i+1}",
            'Title': vid_snippet.get('title'),
            'View': views,
            'View Per Hour': round(views / hours_since_published, 2) if hours_since_published > 0 else 0,
            'Published date of video': published_at.strftime('%Y-%m-%d %H:%M:%S'),
            'Tháng đăng video': published_at.month,
            'Tuổi của video (ngày)': (now_utc - published_at).days,
            'Tags': ", ".join(vid_snippet.get('tags', [])).strip() or "Không có",
            'Video Description': vid_snippet.get('description'),
            'Link video': f"https://www.youtube.com/watch?v={video['id']}",
            'Duration (Minutes)': parse_duration(vid_content.get('duration', 'PT0S')),
            'Link Thumbnail': vid_snippet.get('thumbnails', {}).get('high', {}).get('url'),
        })

    return channel_info, videos_list

def get_basic_channel_info(channel_id, api_key):
    """Lấy thông tin cơ bản của kênh cho chức năng lọc"""
    channel_stats_url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&id={channel_id}&key={api_key}"
    response = requests.get(channel_stats_url)
    if response.status_code != 200 or not response.json().get('items'):
        return None

    channel_data = response.json()['items'][0]
    snippet = channel_data.get('snippet', {})
    stats = channel_data.get('statistics', {})

    subscribers = int(stats.get('subscriberCount', 0))
    total_videos = int(stats.get('videoCount', 0))
    total_views = int(stats.get('viewCount', 0))
    creation_date_str = snippet.get('publishedAt').replace('Z', '')
    creation_date = datetime.fromisoformat(creation_date_str)

    return {
        'Channel Name': snippet.get('title'),
        'Channel Link': f"https://www.youtube.com/channel/{channel_id}",
        'Channel Tags': snippet.get('customUrl', 'Không có'),
        'Channel Description': snippet.get('description', ''),
        'Subscribers': subscribers,
        'Total Views': total_views,
        'Total Videos': total_videos,
        'Country': snippet.get('country', 'Không rõ'),
        'Channel Creation Date': creation_date.strftime('%Y-%m-%d'),
        'Channel Age (Months)': round((datetime.now() - creation_date).days / 30.44)
    }

def search_channels_by_keyword(keyword, api_key, max_results=100, min_subscribers=1000, min_videos=10, country='US'):
    """Tìm kiếm kênh theo từ khóa với các bộ lọc"""
    all_channels = []
    next_page_token = None
    total_fetched = 0

    while total_fetched < max_results:
        # Tìm kiếm kênh
        search_url = f"https://www.googleapis.com/youtube/v3/search?part=snippet&type=channel&q={keyword}&maxResults=50&key={api_key}"
        if next_page_token:
            search_url += f"&pageToken={next_page_token}"
        if country and country != 'ALL':
            search_url += f"&regionCode={country}"

        response = requests.get(search_url)
        if response.status_code != 200:
            break

        data = response.json()
        items = data.get('items', [])

        if not items:
            break

        # Lấy thông tin chi tiết của các kênh
        for item in items:
            if total_fetched >= max_results:
                break

            channel_id = item['id']['channelId']
            channel_info = get_basic_channel_info(channel_id, api_key)

            if channel_info:
                # Áp dụng bộ lọc
                if (channel_info['Subscribers'] >= min_subscribers and
                    channel_info['Total Videos'] >= min_videos):
                    all_channels.append(channel_info)
                    total_fetched += 1

            time.sleep(0.1)  # Tránh spam API

        next_page_token = data.get('nextPageToken')
        if not next_page_token:
            break

    return all_channels

# =======================================================================
# CÁC ROUTE (ĐIỀU HƯỚNG) CỦA FLASK
# =======================================================================

# Route 1: Hiển thị trang web (HTML)
@app.route('/')
def index():
    return render_template('index.html')

# Route 2: Xử lý yêu cầu phân tích (API Endpoint)
@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.json
        api_key = data.get('apiKey')
        channel_inputs_raw = data.get('channels', '')

        if not api_key:
            return jsonify({'error': 'Vui lòng nhập API Key'}), 400

        # Tách danh sách kênh (mỗi kênh 1 dòng)
        channel_inputs = [line.strip() for line in channel_inputs_raw.split('\n') if line.strip()]

        if not channel_inputs:
            return jsonify({'error': 'Vui lòng nhập danh sách kênh'}), 400

        all_channels_data = []
        all_videos_data = []

        for identifier in channel_inputs:
            channel_id = get_channel_id(identifier, api_key)
            if not channel_id:
                continue # Bỏ qua nếu không tìm thấy ID

            channel_info, videos_list = get_channel_and_video_data(channel_id, api_key)

            if channel_info:
                all_channels_data.append(channel_info)
            if videos_list:
                all_videos_data.extend(videos_list)

            time.sleep(0.5) # Thêm độ trễ nhỏ để tránh spam API

        if not all_channels_data:
            return jsonify({'error': 'Không thể lấy dữ liệu cho bất kỳ kênh nào. Vui lòng kiểm tra lại URL/ID và API Key.'}), 400

        # Chuyển đổi DataFrames thành chuỗi CSV
        df_channels = pd.DataFrame(all_channels_data)

        # Sắp xếp cột cho file video (nếu có)
        if all_videos_data:
            df_videos = pd.DataFrame(all_videos_data)
            column_order = [
                'Channel Name', 'Tổng Sub Kênh', 'Tổng Video Kênh', 'View 30 Ngày Của Kênh',
                'Phân loại top video', 'Title', 'View', 'View Per Hour',
                'Published date of video', 'Tháng đăng video', 'Tuổi của video (ngày)',
                'Duration (Minutes)', 'Tags', 'Link video', 'Link Thumbnail',
                'Video Description'
            ]
            df_videos = df_videos.reindex(columns=column_order)
            video_csv_string = df_videos.to_csv(index=False, encoding='utf-8-sig')
        else:
            video_csv_string = ""

        channel_csv_string = df_channels.to_csv(index=False, encoding='utf-8-sig')

        # Trả kết quả về cho JavaScript
        return jsonify({
            'channelCsv': channel_csv_string,
            'videoCsv': video_csv_string
        })

    except Exception as e:
        return jsonify({'error': f'Đã xảy ra lỗi máy chủ: {str(e)}'}), 500

# Route 3: Xử lý yêu cầu lọc kênh (API Endpoint)
@app.route('/run-filter', methods=['POST'])
def run_filter():
    try:
        data = request.json
        api_key = data.get('apiKey')
        keywords_raw = data.get('keywords', '')
        min_subscribers = int(data.get('minSubscribers', 1000))
        min_videos = int(data.get('minVideos', 10))
        country = data.get('country', 'US')

        if not api_key:
            return jsonify({'error': 'Vui lòng nhập API Key'}), 400

        if not keywords_raw:
            return jsonify({'error': 'Vui lòng nhập từ khóa tìm kiếm'}), 400

        # Tách danh sách từ khóa (phân cách bằng dấu phẩy hoặc xuống dòng)
        keywords_list = [k.strip() for k in keywords_raw.replace('\n', ',').split(',') if k.strip()]

        if not keywords_list:
            return jsonify({'error': 'Vui lòng nhập từ khóa tìm kiếm'}), 400

        all_channels = []
        seen_channel_ids = set()

        # Tìm kiếm theo từng từ khóa
        for keyword in keywords_list:
            channels = search_channels_by_keyword(
                keyword,
                api_key,
                max_results=100,
                min_subscribers=min_subscribers,
                min_videos=min_videos,
                country=country
            )

            # Loại bỏ trùng lặp
            for channel in channels:
                channel_link = channel['Channel Link']
                if channel_link not in seen_channel_ids:
                    seen_channel_ids.add(channel_link)
                    all_channels.append(channel)

            # Giới hạn tổng số kênh
            if len(all_channels) >= 100:
                all_channels = all_channels[:100]
                break

        if not all_channels:
            return jsonify({'error': 'Không tìm thấy kênh nào phù hợp với tiêu chí lọc. Vui lòng thử lại với các tiêu chí khác.'}), 400

        # Chuyển đổi sang DataFrame và CSV
        df_channels = pd.DataFrame(all_channels)

        # Sắp xếp cột theo yêu cầu
        column_order = [
            'Channel Name', 'Channel Link', 'Channel Tags', 'Channel Description',
            'Subscribers', 'Total Views', 'Total Videos', 'Country',
            'Channel Creation Date', 'Channel Age (Months)'
        ]
        df_channels = df_channels.reindex(columns=column_order)
        channel_csv_string = df_channels.to_csv(index=False, encoding='utf-8-sig')

        # Trả kết quả về cho JavaScript
        return jsonify({
            'channelCsv': channel_csv_string,
            'totalChannels': len(all_channels)
        })

    except Exception as e:
        return jsonify({'error': f'Đã xảy ra lỗi máy chủ: {str(e)}'}), 500

# Chạy ứng dụng
if __name__ == '__main__':
    app.run(debug=True)