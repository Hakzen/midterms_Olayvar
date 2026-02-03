#!/usr/bin/env python3
"""
AlertAid Sample Log Generator

Generates realistic AI training and inference logs for testing AlertAid.
Creates various scenarios including normal operation, errors, resource spikes,
and performance issues to demonstrate the observability features.
"""

import json
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

class LogGenerator:
    def __init__(self):
        self.models = ['llama3-8b', 'llama3-70b', 'mistral-7b', 'mixtral-8x7b', 'gpt-neo-20b']
        self.datasets = ['custom_v1', 'webcrawl_2024', 'code_dataset', 'multilingual_v2', 'synthetic_data']
        self.run_ids = ['exp_001', 'exp_002', 'exp_003', 'prod_run_001', 'test_run_005']
        self.events = ['training_step', 'inference', 'data_load', 'model_save', 'system_check', 'other']
        
        # Error messages that commonly occur in AI training
        self.error_messages = [
            'CUDA out of memory. Tried to allocate 2.34 GiB',
            'GPU memory insufficient for batch size',
            'Gradient overflow detected, reducing batch size',
            'Loss became NaN, stopping training',
            'Checkpoint save failed: disk space insufficient',
            'Data loading timeout after 30 seconds',
            'Invalid tensor shape encountered',
            'Optimizer state corrupted',
            'Learning rate scheduler error',
            'Model checkpoint not found',
            'Distributed training synchronization failed',
            'Mixed precision training error',
            'Dataset index out of bounds',
            'Tokenizer vocabulary mismatch',
            'Memory leak detected in attention layer'
        ]
        
        self.warning_messages = [
            'GPU temperature approaching threshold (85°C)',
            'High memory usage detected (90%)',
            'Slow data loading pipeline',
            'Gradient clipping activated frequently',
            'Learning rate decayed to minimum',
            'Validation loss not improving',
            'Checkpoint size larger than expected',
            'Network latency increased',
            'Disk space running low (15% remaining)',
            'CPU usage consistently high'
        ]
        
        self.info_messages = [
            'Training step completed successfully',
            'Model checkpoint saved',
            'Validation metrics computed',
            'Learning rate updated',
            'Data batch processed',
            'Epoch completed',
            'Model weights initialized',
            'Optimizer state reset',
            'Gradient norm within normal range',
            'Memory usage stable'
        ]

    def generate_timestamps(self, count, start_time=None):
        """Generate sequential timestamps for a run"""
        if start_time is None:
            start_time = datetime.now() - timedelta(hours=24)
        
        timestamps = []
        current_time = start_time
        
        for i in range(count):
            # Random interval between 1-60 seconds
            interval = timedelta(seconds=random.randint(1, 60))
            current_time += interval
            timestamps.append(current_time)
        
        return timestamps

    def generate_normal_run(self, run_id, model_name, dataset, num_events=100):
        """Generate logs for a normal training run"""
        timestamps = self.generate_timestamps(num_events)
        logs = []
        
        for i, timestamp in enumerate(timestamps):
            # Simulate resource usage patterns
            progress = i / num_events
            
            # CPU usage: 60-85% with some variation
            cpu = 60 + random.uniform(0, 25) + random.gauss(0, 5)
            cpu = max(0, min(100, cpu))
            
            # GPU usage: 70-95% for training
            gpu = 70 + random.uniform(0, 25) + random.gauss(0, 3)
            gpu = max(0, min(100, gpu))
            
            # RAM usage: gradually increases during training
            ram = 8 + progress * 4 + random.uniform(-1, 2)
            ram = max(0, min(32, ram))
            
            # VRAM usage: stable with some variation
            vram = 6 + random.uniform(-1, 2)
            vram = max(0, min(12, vram))
            
            # Disk usage: slowly increases
            disk = 100 + progress * 20 + random.uniform(-5, 5)
            disk = max(0, min(500, disk))
            
            # Event type distribution
            if i % 10 == 0:
                event = 'system_check'
                status = 'info'
                message = random.choice(self.info_messages)
            elif i % 50 == 0 and i > 0:
                event = 'model_save'
                status = 'info'
                message = f'Model checkpoint saved at step {i}'
            else:
                event = 'training_step'
                # 95% chance of info, 5% chance of warning
                status = 'warning' if random.random() < 0.05 else 'info'
                if status == 'warning':
                    message = random.choice(self.warning_messages)
                else:
                    message = f'Training step {i} completed'
            
            logs.append({
                'timestamp': timestamp.isoformat(),
                'run_id': run_id,
                'event': event,
                'status': status,
                'message': message,
                'cpu': round(cpu, 1),
                'ram': round(ram, 1),
                'gpu': round(gpu, 1),
                'vram': round(vram, 1),
                'disk': round(disk, 1),
                'model': model_name,
                'dataset': dataset
            })
        
        return logs

    def generate_error_run(self, run_id, model_name, dataset, num_events=50):
        """Generate logs for a run with errors"""
        timestamps = self.generate_timestamps(num_events)
        logs = []
        
        # Simulate a run that fails partway through
        failure_point = random.randint(20, 40)
        
        for i, timestamp in enumerate(timestamps):
            if i < failure_point:
                # Normal operation before failure
                cpu = 60 + random.uniform(0, 20)
                gpu = 75 + random.uniform(0, 20)
                ram = 8 + (i / failure_point) * 3
                vram = 6 + random.uniform(-1, 1)
                disk = 100 + i * 2
                
                event = 'training_step'
                status = 'info'
                message = f'Training step {i} completed'
            else:
                # After failure - high resource usage, errors
                cpu = 90 + random.uniform(0, 10)
                gpu = 95 + random.uniform(0, 5)
                ram = 15 + random.uniform(0, 5)
                vram = 10 + random.uniform(0, 2)
                disk = 150 + i
                
                event = random.choice(['training_step', 'system_check'])
                status = 'error'
                message = random.choice(self.error_messages)
            
            logs.append({
                'timestamp': timestamp.isoformat(),
                'run_id': run_id,
                'event': event,
                'status': status,
                'message': message,
                'cpu': round(cpu, 1),
                'ram': round(ram, 1),
                'gpu': round(gpu, 1),
                'vram': round(vram, 1),
                'disk': round(disk, 1),
                'model': model_name,
                'dataset': dataset
            })
        
        return logs

    def generate_resource_spike_run(self, run_id, model_name, dataset, num_events=80):
        """Generate logs with resource spikes"""
        timestamps = self.generate_timestamps(num_events)
        logs = []
        
        spike_points = [20, 40, 60]  # Points where spikes occur
        
        for i, timestamp in enumerate(timestamps):
            if i in spike_points:
                # Resource spike
                cpu = 95 + random.uniform(0, 5)
                gpu = 98 + random.uniform(0, 2)
                ram = 20 + random.uniform(0, 5)
                vram = 11 + random.uniform(0, 1)
                disk = 200 + random.uniform(0, 50)
                
                event = 'system_check'
                status = 'warning'
                message = 'High resource usage detected during spike'
            else:
                # Normal operation
                cpu = 60 + random.uniform(0, 15)
                gpu = 70 + random.uniform(0, 20)
                ram = 8 + random.uniform(0, 3)
                vram = 6 + random.uniform(-1, 2)
                disk = 100 + i * 1.5
                
                event = 'training_step'
                status = 'info'
                message = f'Training step {i} completed'
            
            logs.append({
                'timestamp': timestamp.isoformat(),
                'run_id': run_id,
                'event': event,
                'status': status,
                'message': message,
                'cpu': round(cpu, 1),
                'ram': round(ram, 1),
                'gpu': round(gpu, 1),
                'vram': round(vram, 1),
                'disk': round(disk, 1),
                'model': model_name,
                'dataset': dataset
            })
        
        return logs

    def generate_inference_run(self, run_id, model_name, dataset, num_events=60):
        """Generate logs for an inference run"""
        timestamps = self.generate_timestamps(num_events)
        logs = []
        
        for i, timestamp in enumerate(timestamps):
            # Inference typically uses less resources than training
            cpu = 30 + random.uniform(0, 30)
            gpu = 50 + random.uniform(0, 40)
            ram = 6 + random.uniform(0, 4)
            vram = 4 + random.uniform(0, 3)
            disk = 80 + random.uniform(0, 20)
            
            event = 'inference'
            status = 'info'
            message = f'Inference request {i} processed'
            
            # Occasionally have warnings
            if random.random() < 0.1:
                status = 'warning'
                message = random.choice(self.warning_messages)
            
            logs.append({
                'timestamp': timestamp.isoformat(),
                'run_id': run_id,
                'event': event,
                'status': status,
                'message': message,
                'cpu': round(cpu, 1),
                'ram': round(ram, 1),
                'gpu': round(gpu, 1),
                'vram': round(vram, 1),
                'disk': round(disk, 1),
                'model': model_name,
                'dataset': dataset
            })
        
        return logs

    def save_logs(self, logs, filename, format='json'):
        """Save logs to file in specified format"""
        output_dir = Path('sample_logs')
        output_dir.mkdir(exist_ok=True)
        
        filepath = output_dir / filename
        
        if format == 'json':
            with open(filepath, 'w') as f:
                json.dump(logs, f, indent=2)
        elif format == 'csv':
            if logs:
                with open(filepath, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=logs[0].keys())
                    writer.writeheader()
                    writer.writerows(logs)
        
        print(f"Generated {len(logs)} logs in {filepath}")

    def generate_all_samples(self):
        """Generate all sample log files"""
        print("Generating sample AI logs for AlertAid...")
        
        # Normal training runs
        normal_logs = self.generate_normal_run(
            'exp_001', 'llama3-8b', 'custom_v1', 150
        )
        self.save_logs(normal_logs, 'normal_training_run.json', 'json')
        
        # Error-prone run
        error_logs = self.generate_error_run(
            'exp_002', 'mistral-7b', 'webcrawl_2024', 60
        )
        self.save_logs(error_logs, 'error_prone_run.json', 'json')
        
        # Resource spike run
        spike_logs = self.generate_resource_spike_run(
            'exp_003', 'llama3-70b', 'code_dataset', 100
        )
        self.save_logs(spike_logs, 'resource_spike_run.json', 'json')
        
        # Inference run
        inference_logs = self.generate_inference_run(
            'prod_run_001', 'mixtral-8x7b', 'multilingual_v2', 80
        )
        self.save_logs(inference_logs, 'inference_run.json', 'json')
        
        # CSV format sample
        csv_logs = self.generate_normal_run(
            'test_run_005', 'gpt-neo-20b', 'synthetic_data', 50
        )
        self.save_logs(csv_logs, 'sample_logs.csv', 'csv')
        
        # Mixed scenario with multiple runs
        all_logs = []
        scenarios = [
            (self.generate_normal_run, 'exp_004', 'llama3-8b', 'custom_v1', 80),
            (self.generate_error_run, 'exp_005', 'mistral-7b', 'webcrawl_2024', 40),
            (self.generate_inference_run, 'prod_run_002', 'mixtral-8x7b', 'multilingual_v2', 60),
        ]
        
        for generator, run_id, model, dataset, count in scenarios:
            all_logs.extend(generator(run_id, model, dataset, count))
        
        # Sort by timestamp
        all_logs.sort(key=lambda x: x['timestamp'])
        self.save_logs(all_logs, 'mixed_scenarios.json', 'json')
        
        print(f"\nGenerated {len(all_logs)} total log entries across 6 sample files")
        print("Files created in 'sample_logs/' directory:")
        print("- normal_training_run.json")
        print("- error_prone_run.json") 
        print("- resource_spike_run.json")
        print("- inference_run.json")
        print("- sample_logs.csv")
        print("- mixed_scenarios.json")

if __name__ == '__main__':
    generator = LogGenerator()
    generator.generate_all_samples()
