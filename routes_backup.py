@app.route('/testimonials')
def testimonials():
    """Demo testimonials page for authenticated users"""
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    
    # Sample testimonials data that could be from database
    demo_testimonials = [
        {
            'id': 1,
            'user_name': 'Emma Rodriguez',
            'user_title': 'Photographer',
            'user_avatar_color': 'from-blue-400 to-blue-600',
            'content': 'SocialSphere has completely transformed how I share my photography work. The image quality is amazing and the engagement from the community is incredible!',
            'rating': 5,
            'date': '2 days ago',
            'verified': True
        },
        {
            'id': 2,
            'user_name': 'James Park',
            'user_title': 'Small Business Owner',
            'user_avatar_color': 'from-green-400 to-green-600',
            'content': 'As a small business owner, SocialSphere has helped me connect with customers in a more authentic way. The messaging feature is perfect for customer service.',
            'rating': 5,
            'date': '1 week ago',
            'verified': True
        },
        {
            'id': 3,
            'user_name': 'Lisa Thompson',
            'user_title': 'Travel Blogger',
            'user_avatar_color': 'from-purple-400 to-pink-500',
            'content': 'The story feature is perfect for my travel content! I love how easy it is to share experiences and the 24-hour format keeps my content fresh.',
            'rating': 5,
            'date': '3 days ago',
            'verified': True
        },
        {
            'id': 4,
            'user_name': 'David Kim',
            'user_title': 'Fitness Coach',
            'user_avatar_color': 'from-red-400 to-orange-500',
            'content': 'SocialSphere has the best community feel of any platform I\'ve used. My fitness tips reach the right audience and the interaction is genuinely helpful.',
            'rating': 5,
            'date': '5 days ago',
            'verified': True
        },
        {
            'id': 5,
            'user_name': 'Maria Garcia',
            'user_title': 'Art Teacher',
            'user_avatar_color': 'from-teal-400 to-cyan-500',
            'content': 'I use SocialSphere to share my students\' artwork and connect with other educators. The platform makes collaboration so much easier.',
            'rating': 5,
            'date': '1 week ago',
            'verified': True
        },
        {
            'id': 6,
            'user_name': 'Alex Chen',
            'user_title': 'Music Producer',
            'user_avatar_color': 'from-indigo-400 to-purple-600',
            'content': 'The audio and video sharing capabilities are top-notch. I can share my music production process and get real feedback from fellow musicians.',
            'rating': 5,
            'date': '4 days ago',
            'verified': True
        }
    ]
    
    return render_template('testimonials.html', testimonials=demo_testimonials)
