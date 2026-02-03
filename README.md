# Sentinel AI

A comprehensive AI observability platform for monitoring, analyzing, and visualizing AI system performance and health in real-time.

## 🚀 Features

### Core Monitoring
- **Real-time Dashboard**: Live metrics and analytics
- **Event Viewer**: Searchable log event browser with filtering
- **Error Analysis**: Comprehensive error tracking and analysis
- **System Health**: Resource monitoring (CPU, RAM, GPU, VRAM, Disk)
- **Run Management**: Track and compare AI training/inference runs

### Smart Analytics
- **Anomaly Detection**: Statistical analysis to identify unusual patterns
- **Error Clustering**: Group similar errors for pattern analysis
- **Performance Analysis**: Deep dive into model performance metrics
- **Bottleneck Detection**: Identify system performance constraints
- **Run Comparison**: Compare performance across different runs

### Data Management
- **Drag & Drop Upload**: Easy log file ingestion
- **Multiple Formats**: Support for JSON, CSV, and TXT log files
- **Automatic Parsing**: Smart log parsing with duplicate detection
- **Bulk Processing**: Efficient handling of large log datasets

## 🛠 Tech Stack

- **Backend**: Django 6.0 with SQLite
- **Frontend**: Django Templates + Tailwind CSS
- **Charts**: Chart.js for interactive visualizations
- **Analytics**: Python-based statistical analysis
- **Database**: SQLite with Django ORM
- **Caching**: Django caching for performance

## 📦 Installation

### Prerequisites
- Python 3.8+
- pip package manager

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd SentinelAI
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

5. **Generate sample data (optional)**
   ```bash
   cd sample_logs
   python generate_logs.py
   ```

6. **Start the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   Open your browser and navigate to `http://127.0.0.1:8000`

## � Usage

### Uploading Log Files

1. Click the **"📤 Upload Logs"** button in the header
2. Drag and drop log files or browse to select them
3. Supported formats:
   - **JSON**: Structured log data
   - **CSV**: Tabular log data
   - **TXT**: Plain text log entries

### Log Format

#### JSON Format
```json
{
  "timestamp": "2026-02-04T10:00:00Z",
  "run_id": "run_001",
  "event": "training_step",
  "status": "info",
  "message": "Starting training epoch 1",
  "cpu": 45.2,
  "ram": 8.1,
  "gpu": 78.5,
  "vram": 6.2,
  "disk": 45.8,
  "model_name": "llama3-8b",
  "dataset": "training_data"
}
```

#### CSV Format
```csv
timestamp,run_id,event,status,message,cpu,ram,gpu,vram,disk,model_name,dataset
2026-02-04T10:00:00Z,run_001,training_step,info,Starting training epoch 1,45.2,8.1,78.5,6.2,45.8,llama3-8b,training_data
```

#### TXT Format
```
2026-02-04 10:00:00 - run_001 - training_step - info - Starting training epoch 1
```

### Features Overview

#### Dashboard
- Real-time metrics (total events, errors, warnings)
- Resource usage trends
- Error distribution charts
- Top model activity
- Recent events table

#### Smart Features
- **Anomalies**: Detect resource spikes, error bursts, performance regressions
- **Error Patterns**: Cluster similar errors and identify recurring issues
- **Run Analysis**: Detailed analysis of individual runs and comparisons

#### System Health
- CPU, RAM, GPU, VRAM, and disk usage monitoring
- Historical trends and patterns
- Resource utilization alerts

## 🏗 Architecture

```
SentinelAI/
├── AlertAid/                 # Django project configuration
│   ├── settings.py         # Django settings
│   ├── urls.py            # Main URL configuration
│   └── wsgi.py            # WSGI configuration
├── events/                 # Main Django app
│   ├── models.py          # EventLog model
│   ├── views.py           # View functions
│   ├── urls.py            # App URL configuration
│   ├── analytics.py       # Smart analytics logic
│   └── templates/         # HTML templates
├── sample_logs/            # Sample log files
│   ├── generate_logs.py   # Log generator script
│   └── *.json, *.csv      # Sample data
└── static/                 # Static files
```

## 🔧 Development

### Running Tests
```bash
python manage.py test
```
├── AlertAid/           # Django project config
├── events/             # Main application
│   ├── models.py       # EventLog model
│   ├── views.py        # All view logic
│   ├── analytics.py    # Smart features engine
│   ├── urls.py         # URL routing
│   └── templates/      # HTML templates
├── sample_logs/        # Sample data generator
└── manage.py          # Django management
```

### Adding New Features
1. **Models**: Extend EventLog or create new models in `events/models.py`
2. **Views**: Add new views in `events/views.py`
3. **Analytics**: Implement new analysis in `events/analytics.py`
4. **Templates**: Create new templates extending `base.html`
5. **URLs**: Update `events/urls.py` for new endpoints

### Performance Considerations
- Database indexes on frequently queried fields
- Pagination for large datasets
- Efficient bulk operations
- Optimized Django ORM queries

## 🎯 Use Cases

### AI/ML Engineers
- **Training Debugging**: Identify why training runs fail
- **Resource Optimization**: Monitor GPU/CPU usage patterns
- **Experiment Tracking**: Compare different model configurations
- **Performance Tuning**: Detect bottlenecks and regressions

### MLOps Teams
- **Production Monitoring**: Real-time inference monitoring
- **Error Analysis**: Quick identification of recurring issues
- **Capacity Planning**: Resource usage trends and forecasting
- **Quality Assurance**: Automated anomaly detection

### Researchers
- **Experiment Management**: Track multiple research runs
- **Reproducibility**: Detailed logging of experiment parameters
- **Collaboration**: Share observability insights with team
- **Publication**: Generate performance metrics for papers

## 🚀 Production Deployment

### Environment Setup
```bash
# Production settings
export DEBUG=False
export SECRET_KEY='your-secret-key'
export ALLOWED_HOSTS='your-domain.com'
```

### Database Optimization
```bash
# Create indexes for better performance
python manage.py dbshell
CREATE INDEX IF NOT EXISTS idx_eventlog_timestamp ON events_eventlog(timestamp);
CREATE INDEX IF NOT EXISTS idx_eventlog_run_id ON events_eventlog(run_id);
```

### Scaling Considerations
- Use PostgreSQL for production (instead of SQLite)
- Implement Redis for caching analytics
- Add Celery for background processing
- Set up monitoring and alerting

## 🤝 Contributing

This is a production-quality observability tool built with real-world requirements. Contributions are welcome for:

- New analytics features
- Additional log format support
- Performance optimizations
- UI/UX improvements
- Documentation enhancements

## 📄 License

MIT License - Feel free to use in commercial and personal projects.

## 🆘 Support

Built for AI engineers by AI engineers. For issues, feature requests, or questions:

1. Check the sample data generator for testing
2. Review the analytics engine for customization
3. Extend the models for your specific use case
4. Use the API endpoints for integration

---

**Sentinel AI** - Your comprehensive AI observability platform 🚀
