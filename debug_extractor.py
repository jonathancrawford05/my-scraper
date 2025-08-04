"""Enhanced LinkedIn extractor with better Scrapy debugging."""

import os
import sys
import json
import logging
import subprocess
import tempfile
from pathlib import Path
from linkedin_extractor import LinkedInProfileExtractor

class DebugLinkedInExtractor(LinkedInProfileExtractor):
    """Enhanced extractor with debug capabilities."""
    
    def _extract_with_scrapy(self, linkedin_profile_url: str):
        """Enhanced Scrapy extraction with detailed debugging."""
        self.logger.info(f"🔍 DEBUG: Extracting profile with Scrapy: {linkedin_profile_url}")
        
        # Create temporary output file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as temp_file:
            temp_output = temp_file.name
        
        try:
            # Get project directory
            project_root = Path(__file__).parent
            self.logger.info(f"🔍 DEBUG: Project root: {project_root}")
            
            # Check if scrapy.cfg exists
            scrapy_cfg = project_root / "scrapy.cfg"
            self.logger.info(f"🔍 DEBUG: scrapy.cfg exists: {scrapy_cfg.exists()}")
            
            # Test scrapy list first
            self.logger.info("🔍 DEBUG: Testing 'scrapy list' command...")
            list_cmd = ['scrapy', 'list']
            list_result = subprocess.run(
                list_cmd,
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            self.logger.info(f"🔍 DEBUG: scrapy list return code: {list_result.returncode}")
            self.logger.info(f"🔍 DEBUG: scrapy list stdout: {list_result.stdout}")
            self.logger.info(f"🔍 DEBUG: scrapy list stderr: {list_result.stderr}")
            
            if list_result.returncode != 0:
                raise RuntimeError(f"scrapy list failed: {list_result.stderr}")
            
            available_spiders = list_result.stdout.strip().split('\n')
            self.logger.info(f"🔍 DEBUG: Available spiders: {available_spiders}")
            
            if 'linkedin_profile' not in available_spiders:
                raise RuntimeError(f"linkedin_profile spider not found. Available: {available_spiders}")
            
            # Build the actual crawl command
            scrapy_cmd = [
                'scrapy', 'crawl', 'linkedin_profile',
                '-a', f'urls={linkedin_profile_url}',
                '-o', temp_output,
                '--nolog'  # Suppress scrapy's logging to avoid confusion
            ]
            
            self.logger.info(f"🔍 DEBUG: Running command: {' '.join(scrapy_cmd)}")
            self.logger.info(f"🔍 DEBUG: Working directory: {project_root}")
            self.logger.info(f"🔍 DEBUG: Output file: {temp_output}")
            
            # Set environment variables
            env = os.environ.copy()
            env['PYTHONPATH'] = str(project_root) + ':' + env.get('PYTHONPATH', '')
            
            # Run scrapy spider with detailed error capture
            result = subprocess.run(
                scrapy_cmd,
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
                env=env
            )
            
            self.logger.info(f"🔍 DEBUG: Scrapy return code: {result.returncode}")
            self.logger.info(f"🔍 DEBUG: Scrapy stdout: {result.stdout}")
            self.logger.info(f"🔍 DEBUG: Scrapy stderr: {result.stderr}")
            
            if result.returncode != 0:
                error_msg = f"Scrapy execution failed with code {result.returncode}"
                if result.stderr:
                    error_msg += f": {result.stderr}"
                if result.stdout:
                    error_msg += f"\nOutput: {result.stdout}"
                raise RuntimeError(error_msg)
            
            # Check if output file exists and has content
            self.logger.info(f"🔍 DEBUG: Checking output file: {temp_output}")
            
            if not os.path.exists(temp_output):
                raise RuntimeError(f"Output file not created: {temp_output}")
            
            file_size = os.path.getsize(temp_output)
            self.logger.info(f"🔍 DEBUG: Output file size: {file_size} bytes")
            
            if file_size == 0:
                raise RuntimeError("Output file is empty - no data extracted")
            
            # Read and parse the output
            with open(temp_output, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                self.logger.info(f"🔍 DEBUG: Raw output content (first 200 chars): {content[:200]}...")
            
            if not content:
                raise RuntimeError("Output file contains no data")
            
            # Handle JSONL format (one JSON object per line)
            lines = content.split('\n')
            for line in lines:
                line = line.strip()
                if line:
                    try:
                        data = json.loads(line)
                        self.logger.info(f"🔍 DEBUG: Successfully parsed JSON data")
                        return data
                    except json.JSONDecodeError as e:
                        self.logger.warning(f"🔍 DEBUG: Failed to parse line as JSON: {e}")
                        continue
            
            # If no valid JSON found, try parsing as single JSON
            try:
                data = json.loads(content)
                self.logger.info(f"🔍 DEBUG: Successfully parsed as single JSON")
                return data
            except json.JSONDecodeError as e:
                raise RuntimeError(f"Failed to parse JSON output: {e}\nContent: {content[:500]}...")
                
        except subprocess.TimeoutExpired:
            raise RuntimeError("Scrapy command timed out after 5 minutes")
        
        except Exception as e:
            self.logger.error(f"🔍 DEBUG: Exception in _extract_with_scrapy: {e}")
            raise
        
        finally:
            # Clean up temporary file
            if os.path.exists(temp_output):
                os.unlink(temp_output)
                self.logger.info(f"🔍 DEBUG: Cleaned up temp file: {temp_output}")


def debug_extract_linkedin_profile(linkedin_profile_url: str, mock: bool = False):
    """Debug version of extract_linkedin_profile with enhanced logging."""
    extractor = DebugLinkedInExtractor()
    return extractor.extract_linkedin_profile(linkedin_profile_url, mock=mock)


if __name__ == "__main__":
    # Test the debug extractor
    import logging
    
    # Set up debug logging
    logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    if len(sys.argv) < 2:
        print("Usage: python debug_extractor.py <profile_url> [--mock]")
        sys.exit(1)
    
    url = sys.argv[1]
    use_mock = "--mock" in sys.argv
    
    try:
        print(f"🔧 DEBUG EXTRACTION: {url}")
        result = debug_extract_linkedin_profile(url, mock=use_mock)
        print("✅ SUCCESS!")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
