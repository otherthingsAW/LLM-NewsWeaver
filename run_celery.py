import os
import sys
from app import create_app
from app.celery_app import celery

app = create_app()

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Run Celery worker or beat')
    parser.add_argument('mode', choices=['worker', 'beat'], help='Run mode: worker or beat')
    parser.add_argument('--loglevel', default='info', help='Logging level')
    parser.add_argument('--concurrency', type=int, default=4, help='Worker concurrency')
    
    args = parser.parse_args()
    
    with app.app_context():
        if args.mode == 'worker':
            argv = [
                'worker',
                '--loglevel=' + args.loglevel,
                '--concurrency=' + str(args.concurrency),
                '-P', 'solo',
            ]
            celery.worker_main(argv)
        elif args.mode == 'beat':
            argv = [
                'beat',
                '--loglevel=' + args.loglevel,
            ]
            celery.worker_main(argv)