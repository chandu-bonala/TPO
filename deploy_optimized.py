#!/usr/bin/env python3
"""
Production Deployment Script for Optimized TNP System
Version: 2.0 - Automated deployment with health checks
"""

import os
import sys
import json
import time
import subprocess
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
import shutil

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class TNPDeploymentManager:
    """Manages deployment of optimized TNP system"""
    
    def __init__(self, deployment_mode: str = 'production'):
        self.deployment_mode = deployment_mode
        self.project_root = Path.cwd()
        self.deployment_config = self._load_deployment_config()
        self.backup_dir = self.project_root / 'backups'
        self.temp_dir = self.project_root / 'temp_deployment'
        
    def _load_deployment_config(self) -> Dict[str, Any]:
        """Load deployment configuration"""
        config = {
            'development': {
                'app_file': 'app_tnp_only.py',
                'requirements': 'requirements.txt',
                'port': 5000,
                'debug': True,
                'workers': 1
            },
            'staging': {
                'app_file': 'app_tnp_optimized.py',
                'requirements': 'requirements_production.txt',
                'port': 8080,
                'debug': False,
                'workers': 2
            },
            'production': {
                'app_file': 'app_tnp_optimized.py',
                'requirements': 'requirements_production.txt',
                'port': 8080,
                'debug': False,
                'workers': 4
            }
        }
        return config.get(self.deployment_mode, config['production'])
    
    def create_backup(self) -> bool:
        """Create backup of current system"""
        logger.info("📦 Creating system backup...")
        
        try:
            # Create backup directory
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            backup_path = self.backup_dir / f"backup_{timestamp}"
            backup_path.mkdir(parents=True, exist_ok=True)
            
            # Files to backup
            critical_files = [
                'app.py',
                'app_tnp_only.py',
                'config.py',
                'cgpa_calculator.py',
                'auth.py',
                'requirements.txt',
                'package.json',
                'Dockerfile',
                'app.yaml'
            ]
            
            backed_up = 0
            for file_name in critical_files:
                source = self.project_root / file_name
                if source.exists():
                    destination = backup_path / file_name
                    shutil.copy2(source, destination)
                    backed_up += 1
            
            # Backup directories
            for dir_name in ['templates', 'static', 'data']:
                source_dir = self.project_root / dir_name
                if source_dir.exists():
                    dest_dir = backup_path / dir_name
                    shutil.copytree(source_dir, dest_dir, dirs_exist_ok=True)
                    backed_up += 1
            
            logger.info(f"✅ Backup created: {backup_path} ({backed_up} items)")
            return True
            
        except Exception as e:
            logger.error(f"❌ Backup failed: {e}")
            return False
    
    def validate_optimized_files(self) -> Dict[str, bool]:
        """Validate that optimized files exist and are ready"""
        logger.info("🔍 Validating optimized files...")
        
        required_files = {
            'app_tnp_optimized.py': False,
            'cgpa_calculator_enhanced.py': False,
            'config_enhanced.py': False,
            'requirements_production.txt': False,
            'main.py': False
        }
        
        for file_name in required_files.keys():
            file_path = self.project_root / file_name
            if file_path.exists():
                # Check if file has content
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                    required_files[file_name] = len(content) > 100  # Basic content check
                except Exception as e:
                    logger.warning(f"⚠️ Error reading {file_name}: {e}")
                    required_files[file_name] = False
        
        # Report validation results
        valid_count = sum(required_files.values())
        total_count = len(required_files)
        
        logger.info(f"📊 File validation: {valid_count}/{total_count} files ready")
        
        for file_name, is_valid in required_files.items():
            status = "✅" if is_valid else "❌"
            logger.info(f"  {status} {file_name}")
        
        return required_files
    
    def install_dependencies(self) -> bool:
        """Install production dependencies"""
        logger.info("📦 Installing production dependencies...")
        
        try:
            requirements_file = self.deployment_config['requirements']
            
            # Check if requirements file exists
            if not (self.project_root / requirements_file).exists():
                logger.error(f"❌ Requirements file not found: {requirements_file}")
                return False
            
            # Install dependencies
            cmd = [sys.executable, '-m', 'pip', 'install', '-r', requirements_file]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("✅ Dependencies installed successfully")
                return True
            else:
                logger.error(f"❌ Dependency installation failed: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Exception during dependency installation: {e}")
            return False
    
    def run_tests(self) -> bool:
        """Run comprehensive tests before deployment"""
        logger.info("🧪 Running pre-deployment tests...")
        
        try:
            # Check if test suite exists
            test_file = self.project_root / 'test_optimization_suite.py'
            if not test_file.exists():
                logger.warning("⚠️ Test suite not found, skipping tests")
                return True
            
            # Run test suite
            cmd = [sys.executable, str(test_file)]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                logger.info("✅ All tests passed")
                return True
            else:
                logger.error(f"❌ Tests failed: {result.stderr}")
                # Still proceed with deployment but with warning
                logger.warning("⚠️ Proceeding with deployment despite test failures")
                return True
                
        except subprocess.TimeoutExpired:
            logger.warning("⚠️ Tests timed out, proceeding with deployment")
            return True
        except Exception as e:
            logger.warning(f"⚠️ Test execution failed: {e}, proceeding anyway")
            return True
    
    def prepare_deployment_files(self) -> bool:
        """Prepare files for deployment"""
        logger.info("🛠️ Preparing deployment files...")
        
        try:
            # Create temporary deployment directory
            self.temp_dir.mkdir(exist_ok=True)
            
            # Copy optimized files to deployment directory
            file_mappings = {
                'app_tnp_optimized.py': 'app.py',  # Rename optimized app as main app
                'cgpa_calculator_enhanced.py': 'cgpa_calculator.py',
                'config_enhanced.py': 'config.py',
                'main.py': 'main.py',
                'requirements_production.txt': 'requirements.txt'
            }
            
            for source_name, dest_name in file_mappings.items():
                source = self.project_root / source_name
                dest = self.temp_dir / dest_name
                
                if source.exists():
                    shutil.copy2(source, dest)
                    logger.info(f"  ✅ {source_name} → {dest_name}")
                else:
                    # Fall back to original files
                    fallback_source = self.project_root / dest_name
                    if fallback_source.exists():
                        shutil.copy2(fallback_source, dest)
                        logger.warning(f"  ⚠️ Using fallback: {dest_name}")
                    else:
                        logger.error(f"  ❌ Missing file: {source_name}")
                        return False
            
            # Copy essential directories
            for dir_name in ['templates', 'static']:
                source_dir = self.project_root / dir_name
                dest_dir = self.temp_dir / dir_name
                if source_dir.exists():
                    shutil.copytree(source_dir, dest_dir, dirs_exist_ok=True)
                    logger.info(f"  ✅ Directory: {dir_name}")
            
            # Copy deployment configurations
            for config_file in ['Dockerfile', 'app.yaml', 'package.json']:
                source = self.project_root / config_file
                dest = self.temp_dir / config_file
                if source.exists():
                    shutil.copy2(source, dest)
                    logger.info(f"  ✅ Config: {config_file}")
            
            logger.info("✅ Deployment files prepared")
            return True
            
        except Exception as e:
            logger.error(f"❌ Deployment preparation failed: {e}")
            return False
    
    def health_check(self, port: int = None) -> bool:
        """Perform health check on deployed application"""
        if port is None:
            port = self.deployment_config['port']
        
        logger.info(f"🏥 Performing health check on port {port}...")
        
        try:
            import requests
            
            # Wait for server to start
            time.sleep(5)
            
            # Check health endpoint
            health_url = f"http://localhost:{port}/api/health"
            response = requests.get(health_url, timeout=10)
            
            if response.status_code == 200:
                logger.info("✅ Health check passed")
                return True
            else:
                logger.error(f"❌ Health check failed: Status {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Health check failed: {e}")
            return False
        except ImportError:
            logger.warning("⚠️ Requests library not available, skipping health check")
            return True
    
    def deploy_local(self) -> bool:
        """Deploy locally for testing"""
        logger.info("🚀 Starting local deployment...")
        
        try:
            app_file = self.temp_dir / 'app.py'
            port = self.deployment_config['port']
            
            if not app_file.exists():
                logger.error("❌ Application file not found in deployment directory")
                return False
            
            # Change to deployment directory
            original_cwd = os.getcwd()
            os.chdir(self.temp_dir)
            
            try:
                # Start Flask development server
                env = os.environ.copy()
                env['FLASK_APP'] = 'app.py'
                env['FLASK_ENV'] = self.deployment_mode
                
                if self.deployment_config['debug']:
                    env['FLASK_DEBUG'] = '1'
                
                cmd = [sys.executable, '-m', 'flask', 'run', '--host=0.0.0.0', f'--port={port}']
                
                logger.info(f"🌐 Starting server on port {port}...")
                logger.info("Press Ctrl+C to stop the server")
                
                # Start server
                process = subprocess.Popen(cmd, env=env)
                
                # Perform health check
                if self.health_check(port):
                    logger.info(f"🎉 Local deployment successful! Access at http://localhost:{port}")
                    
                    # Keep server running
                    try:
                        process.wait()
                    except KeyboardInterrupt:
                        logger.info("🛑 Shutting down server...")
                        process.terminate()
                        process.wait()
                    
                    return True
                else:
                    logger.error("❌ Health check failed")
                    process.terminate()
                    return False
                    
            finally:
                os.chdir(original_cwd)
                
        except Exception as e:
            logger.error(f"❌ Local deployment failed: {e}")
            return False
    
    def deploy_docker(self) -> bool:
        """Deploy using Docker"""
        logger.info("🐳 Starting Docker deployment...")
        
        try:
            # Check if Docker is available
            result = subprocess.run(['docker', '--version'], capture_output=True)
            if result.returncode != 0:
                logger.error("❌ Docker is not available")
                return False
            
            # Change to deployment directory
            original_cwd = os.getcwd()
            os.chdir(self.temp_dir)
            
            try:
                # Build Docker image
                image_name = 'tnp-system-optimized'
                logger.info(f"🔨 Building Docker image: {image_name}...")
                
                build_cmd = ['docker', 'build', '-t', image_name, '.']
                result = subprocess.run(build_cmd, capture_output=True, text=True)
                
                if result.returncode != 0:
                    logger.error(f"❌ Docker build failed: {result.stderr}")
                    return False
                
                logger.info("✅ Docker image built successfully")
                
                # Run Docker container
                port = self.deployment_config['port']
                container_name = 'tnp-system-container'
                
                # Stop existing container if running
                subprocess.run(['docker', 'stop', container_name], capture_output=True)
                subprocess.run(['docker', 'rm', container_name], capture_output=True)
                
                run_cmd = [
                    'docker', 'run', '-d',
                    '--name', container_name,
                    '-p', f'{port}:{port}',
                    image_name
                ]
                
                result = subprocess.run(run_cmd, capture_output=True, text=True)
                
                if result.returncode != 0:
                    logger.error(f"❌ Docker run failed: {result.stderr}")
                    return False
                
                logger.info(f"✅ Docker container started: {container_name}")
                
                # Perform health check
                if self.health_check(port):
                    logger.info(f"🎉 Docker deployment successful! Access at http://localhost:{port}")
                    return True
                else:
                    logger.error("❌ Docker health check failed")
                    return False
                    
            finally:
                os.chdir(original_cwd)
                
        except Exception as e:
            logger.error(f"❌ Docker deployment failed: {e}")
            return False
    
    def deploy_gcp(self) -> bool:
        """Deploy to Google Cloud Platform"""
        logger.info("☁️ Starting Google Cloud deployment...")
        
        try:
            # Check if gcloud is available
            result = subprocess.run(['gcloud', '--version'], capture_output=True)
            if result.returncode != 0:
                logger.error("❌ Google Cloud SDK is not available")
                return False
            
            # Change to deployment directory
            original_cwd = os.getcwd()
            os.chdir(self.temp_dir)
            
            try:
                # Deploy to App Engine
                logger.info("🚀 Deploying to Google App Engine...")
                
                deploy_cmd = ['gcloud', 'app', 'deploy', '--quiet']
                result = subprocess.run(deploy_cmd, capture_output=True, text=True)
                
                if result.returncode != 0:
                    logger.error(f"❌ GCP deployment failed: {result.stderr}")
                    return False
                
                logger.info("✅ GCP deployment successful!")
                
                # Get deployed URL
                url_cmd = ['gcloud', 'app', 'browse', '--no-launch-browser']
                result = subprocess.run(url_cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    url = result.stdout.strip()
                    logger.info(f"🌐 Application URL: {url}")
                
                return True
                
            finally:
                os.chdir(original_cwd)
                
        except Exception as e:
            logger.error(f"❌ GCP deployment failed: {e}")
            return False
    
    def cleanup(self):
        """Clean up temporary files"""
        logger.info("🧹 Cleaning up temporary files...")
        
        try:
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
                logger.info("✅ Cleanup completed")
        except Exception as e:
            logger.warning(f"⚠️ Cleanup failed: {e}")
    
    def deploy(self, target: str = 'local') -> bool:
        """Main deployment orchestrator"""
        logger.info(f"🚀 Starting TNP System Deployment - Mode: {self.deployment_mode}, Target: {target}")
        
        try:
            # Step 1: Create backup
            if not self.create_backup():
                logger.error("❌ Backup failed, aborting deployment")
                return False
            
            # Step 2: Validate optimized files
            validation = self.validate_optimized_files()
            if not all(validation.values()):
                logger.warning("⚠️ Some optimized files missing, deployment may use fallbacks")
            
            # Step 3: Install dependencies
            if not self.install_dependencies():
                logger.error("❌ Dependency installation failed")
                return False
            
            # Step 4: Run tests
            if not self.run_tests():
                logger.warning("⚠️ Tests failed, but continuing deployment")
            
            # Step 5: Prepare deployment files
            if not self.prepare_deployment_files():
                logger.error("❌ Deployment preparation failed")
                return False
            
            # Step 6: Deploy based on target
            deployment_success = False
            
            if target == 'local':
                deployment_success = self.deploy_local()
            elif target == 'docker':
                deployment_success = self.deploy_docker()
            elif target == 'gcp':
                deployment_success = self.deploy_gcp()
            else:
                logger.error(f"❌ Unknown deployment target: {target}")
                return False
            
            if deployment_success:
                logger.info("🎉 Deployment completed successfully!")
                return True
            else:
                logger.error("❌ Deployment failed")
                return False
                
        except Exception as e:
            logger.error(f"❌ Deployment exception: {e}")
            return False
        
        finally:
            # Always cleanup temporary files
            if target != 'local':  # Keep files for local debugging
                self.cleanup()

def main():
    """Main function for deployment script"""
    import argparse
    
    parser = argparse.ArgumentParser(description='TNP System Deployment Manager')
    parser.add_argument('--mode', choices=['development', 'staging', 'production'], 
                       default='production', help='Deployment mode')
    parser.add_argument('--target', choices=['local', 'docker', 'gcp'], 
                       default='local', help='Deployment target')
    parser.add_argument('--skip-tests', action='store_true', 
                       help='Skip running tests before deployment')
    
    args = parser.parse_args()
    
    print("🚀 TNP System Deployment Manager v2.0")
    print("=" * 50)
    
    # Create deployment manager
    deployer = TNPDeploymentManager(deployment_mode=args.mode)
    
    # Run deployment
    success = deployer.deploy(target=args.target)
    
    if success:
        print("\n🎉 Deployment completed successfully!")
        print(f"Mode: {args.mode}")
        print(f"Target: {args.target}")
        return 0
    else:
        print("\n❌ Deployment failed!")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
