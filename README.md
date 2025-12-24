# DIBS - Event RSVP + E-Invitation Platform

DIBS is a web-based application that lets anyone create and share beautiful online invitations with RSVP tracking. Guests receive a link or QR code that opens a mobile-friendly event page.

## 🎯 Features

### Core Features
- **Beautiful Invitations**: Create stunning online invitations in minutes
- **RSVP Tracking**: Automatic guest response collection and management
- **QR Code Generation**: Easy sharing via QR codes
- **Mobile-First Design**: Optimized for mobile devices
- **Multi-language Support**: Bahasa Indonesia and English
- **Theme System**: Multiple invitation templates for different event types

### Event Types Supported
- Weddings
- Birthdays
- Aqiqah
- Baby Showers
- Graduations
- Corporate Events
- Seasonal Events
- And more...

### Premium Features
- **Photo Galleries**: Unlimited photo uploads
- **Guestbook**: Collect messages from guests
- **Background Music**: Add audio to invitations
- **Custom Domains**: Personalized URLs
- **Advanced Analytics**: Detailed event statistics

## 🏗️ Architecture

This project is built on Django and follows the same architecture as QuickStore but adapted for event reservations:

### Key Differences from QuickStore
- **Stores → Events**: Core entity changed from stores to events
- **Products → RSVPs**: Instead of products, we have RSVP responses
- **My Stores → My Events**: User dashboard shows events instead of stores
- **Explore Stores → Explore Events**: Public gallery shows events instead of stores

### Models
- `Event`: Main event model (similar to Store)
- `RSVP`: Guest responses to events
- `EventPhoto`: Photo gallery for events
- `Guestbook`: Guest messages and wishes
- `Theme`: Invitation templates
- `UserProfile`: User tier and credits management

### Views Structure
- `landing_page`: Homepage explaining DIBS
- `my_events`: User's event dashboard
- `explore_events`: Public event gallery
- `event_invitation`: Public invitation view
- `event_rsvp`: RSVP form for guests
- `event_guestbook`: Guestbook for events

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Django 5.1+
- PostgreSQL (recommended) or SQLite

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Dibs
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run development server**
   ```bash
   python manage.py runserver
   ```

## 📱 Usage

### For Event Hosts
1. **Sign up** for a DIBS account
2. **Choose a theme** from the themes gallery
3. **Customize** event details, photos, and settings
4. **Share** the invitation link or QR code
5. **Track** RSVPs and manage guest responses

### For Guests
1. **Receive** invitation link or scan QR code
2. **View** beautiful invitation with event details
3. **RSVP** to confirm attendance
4. **Leave messages** in the guestbook
5. **Share** with other guests

## 💰 Pricing

### Free Plan
- 1 simple theme
- Watermark on invitations
- No RSVP tracking
- No photo gallery

### Basic Plan (Rp 49k)
- Remove watermark
- 5-8 premium themes
- Up to 2 photos
- Basic customization

### Premium Plan (Rp 99k)
- All themes unlocked
- Unlimited photos
- Full RSVP tracking
- Guestbook functionality
- Background music
- Custom domains
- Advanced analytics

## 🌐 Internationalization

DIBS supports multiple languages:
- **Bahasa Indonesia** (default)
- **English**

Language switching is available throughout the application.

## 🔧 Configuration

### Environment Variables
```bash
SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=postgresql://user:pass@localhost/dibs
OPENAI_API_KEY=your-openai-key
XENDIT_SECRET_KEY=your-xendit-key
RESEND_API_KEY=your-resend-key
```

### Settings
- **Event Limits**: Configure maximum events per user tier
- **Photo Limits**: Set photo upload limits
- **RSVP Settings**: Configure RSVP options
- **Theme Access**: Control theme availability

## 📊 Analytics

Track important metrics:
- Event views
- RSVP responses
- Guest engagement
- Popular themes
- User activity

## 🔒 Security

- CSRF protection
- XSS prevention
- SQL injection protection
- Rate limiting
- Secure file uploads
- Data validation

## 🚀 Deployment

### Railway (Recommended)
1. Connect your GitHub repository
2. Set environment variables
3. Deploy automatically

### Manual Deployment
1. Set up production database
2. Configure static files
3. Set up email service
4. Configure domain and SSL

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Email: support@dibs.id
- Documentation: [docs.dibs.id]
- Community: [community.dibs.id]

## 🙏 Acknowledgments

- Built with Django and Bootstrap
- Inspired by QuickStore architecture
- Designed for Indonesian market
- Community-driven development

---

**Made with ❤️ in Indonesia**
