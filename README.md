# HouRglass HR System

A comprehensive, accessible HR management system designed specifically for small businesses, with a focus on visual accessibility for users with low vision.

## ✨ **Key Features**

- ✅ **Dark Mode by Default**: Easy on the eyes for low vision users
- ✅ **Text-to-Speech**: Click any text to hear it read aloud
- ✅ **Font Customization**: Adjustable size, family, line height, letter spacing
- ✅ **High Contrast Themes**: Multiple color schemes for different vision needs
- ✅ **Complete HR Management**: Employee database, recruitment, payroll, analytics
- ✅ **WCAG 2.1 AA Compliant**: Built-in accessibility standards
- ✅ **Self-Hosted**: Complete data control and privacy
- ✅ **Modern Stack**: Next.js, FastAPI, PostgreSQL, Docker

## 🚀 **Quick Start**

### **1. Start the System**

```bash
# Clone the repository
git clone <repository-url>
cd hr_project

# Start all services
docker compose up -d

# Check status
docker compose ps
```

### **2. Access the Application**

- **Main App**: <http://localhost:3000>
- **API Docs**: <http://localhost:8000/docs>
- **Health Check**: <http://localhost:8000/health>

### **3. Test Credentials**

- **Username**: admin
- **Password**: password

## 👩‍💼 **For Your Wife (HR Director)**

1. **Open**: <http://localhost:3000>
2. **Login**: Use the test credentials above
3. **Explore**: Navigate through the accessible interface
4. **Test Features**: Try text-to-speech, font adjustments, dark mode
5. **Customize**: Adjust colors and fonts for her specific vision needs

### **Key Accessibility Features**

- **Text-to-Speech**: Every text element is clickable and readable aloud
- **Font Controls**: Adjust size, family, line height, and letter spacing
- **Color Themes**: Switch between dark, light, and high contrast modes
- **Keyboard Navigation**: Full keyboard accessibility support
- **Screen Reader Support**: Proper ARIA labels and semantic HTML
- **Focus Indicators**: Clear visual focus indicators

## 🛠️ **Technology Stack**

### **Frontend**

- **Framework**: Next.js 14 with TypeScript and App Router
- **Styling**: Tailwind CSS with custom accessibility themes
- **State Management**: React Context for accessibility settings
- **Accessibility**: Web Speech API, ARIA labels, keyboard navigation

### **Backend**

- **Framework**: FastAPI with Python 3.11+
- **Database ORM**: SQLAlchemy 2.0 with async support
- **Authentication**: JWT tokens with refresh mechanism
- **Authorization**: Role-based access control (RBAC)
- **Validation**: Pydantic schemas for request/response validation

### **Infrastructure**

- **Containerization**: Docker and Docker Compose
- **Database**: PostgreSQL 15 with Row Level Security
- **Caching**: Redis for session and data caching
- **Monitoring**: Health checks and logging
- **Security**: JWT, RBAC, audit logging, encryption ready

## 📊 **HR Management Features**

### **Employee Management**

- Complete employee lifecycle management
- Employee database with all necessary fields
- Performance tracking and reviews
- Benefits and compensation management
- Employee self-service portal

### **Recruitment Pipeline**

- Job posting management
- Candidate tracking and applications
- Interview scheduling and feedback
- Offer letter generation
- Onboarding process management

### **Payroll System**

- Comprehensive payroll processing
- Tax calculations and deductions
- Benefits administration
- Time tracking and attendance
- Payroll reporting and analytics

### **Analytics & Reporting**

- HR insights and metrics
- Hiring trends and analysis
- Employee turnover analysis
- Payroll analytics and reporting
- Compliance reporting

## 🔒 **Security & Compliance**

### **Built-in Security**

- **Row Level Security**: Database-level access control
- **JWT Authentication**: Secure token-based authentication
- **Role-Based Access**: Fine-grained permissions system
- **Audit Logging**: Complete audit trail for all actions
- **Input Validation**: Pydantic schemas for data validation
- **CORS Configuration**: Proper cross-origin resource sharing

### **Compliance Ready**

- **SOC2**: Audit logging and security controls in place
- **GDPR**: Data protection and privacy controls
- **CCPA**: California privacy compliance ready
- **Data Encryption**: AES-256 encryption ready
- **Data Retention**: Configurable data retention policies
- **Access Controls**: Comprehensive access management

## 🚀 **Development**

### **Prerequisites**

- Docker and Docker Compose
- Git for version control
- Modern web browser for testing

### **Local Development**

```bash
# Clone the repository
git clone <repository-url>
cd hr_project

# Start development environment
docker compose up -d

# View logs
docker compose logs -f

# Stop services
docker compose down
```

### **Testing**

```bash
# Run backend tests
cd backend
pytest

# Run frontend tests
cd frontend
npm test

# Run accessibility tests
npm run test:a11y
```

## 🎨 **Accessibility Features**

### **Visual Accessibility**

- **Dark Mode**: Default dark theme for low vision users
- **High Contrast Themes**: Multiple color schemes for different needs
- **Font Customization**: Size, family, line height, letter spacing controls
- **Color Blind Friendly**: Accessible color combinations
- **Focus Indicators**: Clear visual focus indicators
- **Error Handling**: Accessible error messages and validation

### **Auditory Accessibility**

- **Text-to-Speech**: Web Speech API integration for all content
- **Audio Feedback**: Sound notifications for important events
- **Volume Controls**: Adjustable audio levels
- **Speech Rate**: Configurable reading speed
- **Voice Selection**: Multiple voice options

### **Cognitive Accessibility**

- **Clean Interface**: Minimal clutter and clear navigation
- **Consistent Design**: Predictable layout and interactions
- **Error Prevention**: Clear validation and confirmation dialogs
- **Help System**: Contextual help and documentation
- **Progress Indicators**: Clear feedback for long operations

## ⚙️ **Configuration**

### **Environment Variables**

```bash
# Backend Configuration
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:password@localhost:5432/hourglass
REDIS_URL=redis://localhost:6379

# Frontend Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=HouRglass HR
```

### **Docker Configuration**

```yaml
# docker-compose.yml
version: '3.8'
services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
  backend:
    build: ./backend
    ports:
      - "8000:8000"
  db:
    image: postgres:15
    ports:
      - "5433:5432"
  redis:
    image: redis:7
    ports:
      - "6380:6379"
```

## 🔧 **Performance & Optimization**

### **Optimizations**

- **Database Indexing**: Proper indexes for query performance
- **Caching Strategy**: Redis caching for frequently accessed data
- **Code Splitting**: Dynamic imports for faster loading
- **Image Optimization**: Next.js image optimization
- **Bundle Analysis**: Regular bundle size monitoring

### **Monitoring**

- **Health Checks**: Container and application health monitoring
- **Logging**: Structured logging for debugging and monitoring
- **Metrics**: Performance metrics and analytics
- **Error Tracking**: Comprehensive error monitoring
- **Uptime Monitoring**: Service availability tracking

## 🌐 **Deployment**

### **Self-Hosting**

```bash
# Production deployment
docker compose -f docker-compose.prod.yml up -d

# Backup database
docker exec -t hr_project-db-1 pg_dumpall -c -U postgres > backup.sql

# Restore database
cat backup.sql | docker exec -i hr_project-db-1 psql -U postgres
```

### **Cloud Deployment**

- **Vercel**: Frontend deployment with automatic scaling
- **Railway**: Backend and database hosting
- **Render**: Full-stack deployment with managed services
- **AWS**: Enterprise deployment with ECS and RDS
- **Google Cloud**: Scalable deployment with Cloud Run

## 🎯 **Goals & Achievements**

### **Accessibility Goals** ✅

- **WCAG 2.1 AA Compliance**: Built-in from day one
- **Dark Mode by Default**: Easy on the eyes for low vision users
- **Text-to-Speech**: Web Speech API integration
- **Font Customization**: Complete control over text appearance
- **High Contrast Themes**: Multiple accessible color schemes
- **Keyboard Navigation**: Full accessibility support

### **HR Management Goals** ✅

- **Employee Database**: Complete employee lifecycle management
- **Recruitment Pipeline**: End-to-end candidate tracking
- **Payroll System**: Comprehensive payroll processing
- **Analytics Dashboard**: HR insights and metrics
- **Security & Compliance**: JWT, RBAC, audit logging
- **API Documentation**: Auto-generated OpenAPI docs

## 🛠️ **Development Guidelines**

### **Development Guidelines**

- **Type Safety**: Strict TypeScript and Python typing
- **Code Quality**: ESLint, Prettier, and Flake8
- **Testing**: Comprehensive unit and integration tests
- **Documentation**: Clear code comments and API docs
- **Accessibility**: WCAG 2.1 AA compliance in all features

### **Code Quality**

- **Linting**: ESLint and Flake8 for code quality
- **Formatting**: Prettier and Black for consistent formatting
- **Testing**: Pytest and Jest for comprehensive testing
- **Coverage**: High test coverage requirements
- **Reviews**: Code review process for all changes

## 📚 **Documentation**

- **API Documentation**: <http://localhost:8000/docs>
- **Product Design Document**: `Product_Design_Document.md`
- **Progress Summary**: `PROGRESS_SUMMARY.md`
- **Final Summary**: `FINAL_SUMMARY.md`

## 🆘 **Getting Help**

### **Getting Help**

- **Documentation**: Check the docs folder for detailed guides
- **Issues**: Report bugs and feature requests on GitHub
- **Discussions**: Join community discussions for support
- **Email**: Contact support for urgent issues

## 📊 **System Status**

### **System Status**

- **Health Check**: <http://localhost:8000/health>
- **API Documentation**: <http://localhost:8000/docs>
- **Frontend Application**: <http://localhost:3000>

## 🤝 **Contributing**

We welcome contributions! Please see our contributing guidelines for details.

## 📄 **License**

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 **Acknowledgments**

- Built with accessibility in mind for users with visual impairments
- Inspired by the need for better HR management tools for small businesses
- Thanks to the open source community for the amazing tools and libraries

---

## **Acknowledgments**

Built with ❤️ for accessibility and HR excellence
