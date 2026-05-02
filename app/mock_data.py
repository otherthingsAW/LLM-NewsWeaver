from datetime import datetime, timedelta
from app.models import RSSFeed, UserSettings, Newsletter, db


def init_mock_data():
    rss_feeds = [
        {
            'name': 'TechCrunch',
            'url': 'https://techcrunch.com/feed/',
            'description': 'Breaking technology news',
            'is_active': True
        },
        {
            'name': 'Hacker News',
            'url': 'https://news.ycombinator.com/rss',
            'description': 'Tech news and startup stories',
            'is_active': True
        },
        {
            'name': 'Reddit Programming',
            'url': 'https://www.reddit.com/r/programming/.rss',
            'description': 'Programming discussions',
            'is_active': True
        },
        {
            'name': 'The Verge',
            'url': 'https://www.theverge.com/rss/index.xml',
            'description': 'Technology news and culture',
            'is_active': False
        }
    ]
    
    for feed_data in rss_feeds:
        if not RSSFeed.query.filter_by(url=feed_data['url']).first():
            feed = RSSFeed(**feed_data)
            db.session.add(feed)
    
    if not UserSettings.query.first():
        settings = UserSettings(
            email_frequency='weekly',
            email_time='09:00',
            email_day='monday'
        )
        db.session.add(settings)
    
    newsletters = [
        {
            'title': 'Weekly Tech Digest - May 2026',
            'summary': 'This week we cover the latest developments in AI, quantum computing, and web technologies. Highlights include breakthroughs in large language models and new frameworks for building modern web applications.',
            'cover_image': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=technology%20newsletter%20cover%20with%20modern%20tech%20elements&image_size=landscape_16_9',
            'created_at': datetime.utcnow(),
            'sent_at': datetime.utcnow(),
            'article_count': 12
        },
        {
            'title': 'AI Innovation Report',
            'summary': 'A comprehensive overview of recent AI innovations including GPT-5 developments, computer vision advances, and AI ethics discussions.',
            'cover_image': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=artificial%20intelligence%20newsletter%20cover%20futuristic&image_size=landscape_16_9',
            'created_at': datetime.utcnow() - timedelta(days=7),
            'sent_at': datetime.utcnow() - timedelta(days=7),
            'article_count': 8
        },
        {
            'title': 'Web Development Trends 2026',
            'summary': 'Exploring the latest trends in web development including React Server Components, Edge Computing, and new CSS features.',
            'cover_image': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=web%20development%20newsletter%20cover%20modern%20design&image_size=landscape_16_9',
            'created_at': datetime.utcnow() - timedelta(days=14),
            'sent_at': datetime.utcnow() - timedelta(days=14),
            'article_count': 15
        },
        {
            'title': 'Cloud Computing Update',
            'summary': 'Latest news from cloud computing providers including AWS, Azure, and Google Cloud. Focus on serverless architectures and cost optimization.',
            'cover_image': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cloud%20computing%20newsletter%20cover%20sky%20themed&image_size=landscape_16_9',
            'created_at': datetime.utcnow() - timedelta(days=21),
            'sent_at': datetime.utcnow() - timedelta(days=21),
            'article_count': 10
        },
        {
            'title': 'Security and Privacy Report',
            'summary': 'Important security updates, vulnerability disclosures, and privacy best practices for developers and organizations.',
            'cover_image': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cybersecurity%20newsletter%20cover%20shield%20icon&image_size=landscape_16_9',
            'created_at': datetime.utcnow() - timedelta(days=28),
            'sent_at': datetime.utcnow() - timedelta(days=28),
            'article_count': 7
        }
    ]
    
    for newsletter_data in newsletters:
        if not Newsletter.query.filter_by(title=newsletter_data['title']).first():
            newsletter = Newsletter(**newsletter_data)
            db.session.add(newsletter)
    
    db.session.commit()
