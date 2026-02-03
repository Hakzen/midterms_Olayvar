# TODO: Build AlertAid - Local AI Observability Platform

## Phase 1: Database & Models
- [x] Update Event model to EventLog with AI-specific fields (run_id, event, status, message, cpu, ram, gpu, vram, disk, model_name, dataset, source_file)
- [x] Add indexes for timestamp, run_id, status
- [x] Add unique constraints for duplicate detection
- [x] Run makemigrations and migrate

## Phase 2: Views & Backend Logic
- [x] Update existing views to use EventLog model
- [x] Add dashboard view with analytics (events over time, resource charts, error analysis)
- [x] Add event_viewer view with pagination, search, filters (time range, status, run_id, model, dataset, category)
- [x] Enhance upload_file view for bulk insert, normalization, auto-tagging
- [x] Add errors view for error-specific analytics
- [x] Add system_health view for resource monitoring
- [x] Add runs view for run comparison

## Phase 3: URLs & Routing
- [x] Update urls.py with new routes (dashboard, event_viewer, errors, system_health, runs)
- [x] Ensure all routes are properly configured

## Phase 4: Templates & Frontend
- [x] Update base.html with persistent header (logo, search, upload), sidebar (navigation), footer (version)
- [x] Create dashboard.html with Chart.js panels (events timeline, resource charts, error pie, etc.)
- [x] Create event_viewer.html with paginated table, filters, search
- [x] Create errors.html, system_health.html, runs.html templates
- [x] Update existing templates to extend base.html and use new model
- [x] Integrate Tailwind CSS dark theme
- [x] Add Chart.js CDN and scripts

## Phase 5: Static Files & JS
- [x] Update style.css with Tailwind dark theme styles
- [x] Create drag_drop.js for drag & drop upload functionality
- [x] Ensure static files are served correctly

## Phase 6: Sample Data & Scripts
- [x] Create generate_logs.py script to produce example JSON/CSV/TXT logs
- [x] Generate sample log files for testing

## Phase 7: Documentation & Setup
- [x] Create README.md with setup instructions, usage guide
- [x] Ensure offline functionality and no external dependencies

## Phase 8: Testing & Polish
- [x] Test drag & drop uploads
- [x] Test analytics and visualizations
- [x] Test filters and search
- [x] Ensure professional UX and consistency
- [x] Final polish and optimization
