import psutil
import platform
import subprocess
import re

class SystemAnalyzer:
    def __init__(self):
        self.system_info = {}
        
    def get_system_info(self):
        """Get detailed system information"""
        try:
            # CPU Information
            cpu_info = self.get_cpu_info()
            
            # GPU Information
            gpu_info = self.get_gpu_info()
            
            # RAM Information
            ram_info = self.get_ram_info()
            
            # Storage Information
            storage_info = self.get_storage_info()
            
            # OS Information
            os_info = self.get_os_info()
            
            # DirectX Information
            directx_info = self.get_directx_info()
            
            self.system_info = {
                'cpu': cpu_info,
                'gpu': gpu_info,
                'ram': ram_info,
                'storage': storage_info,
                'os': os_info,
                'directx': directx_info
            }
            
            return self.system_info
            
        except Exception as e:
            print(f"Error getting system info: {e}")
            return {}
    
    def get_cpu_info(self):
        """Get CPU information"""
        try:
            # Get CPU name
            if platform.system() == "Windows":
                import wmi
                c = wmi.WMI()
                cpu_name = c.Win32_Processor()[0].Name.strip()
            else:
                cpu_name = platform.processor()
            
            # Get CPU cores and frequency
            cores = psutil.cpu_count(logical=False)
            logical_cores = psutil.cpu_count(logical=True)
            freq = psutil.cpu_freq()
            
            cpu_str = f"{cpu_name} ({cores}C/{logical_cores}T)"
            if freq:
                cpu_str += f" @ {freq.max:.1f}GHz"
                
            return cpu_str
            
        except Exception as e:
            return f"Unknown CPU (Error: {e})"
    
    def get_gpu_info(self):
        """Get GPU information"""
        try:
            if platform.system() == "Windows":
                import wmi
                c = wmi.WMI()
                gpus = []
                for gpu in c.Win32_VideoController():
                    if gpu.Name and "Microsoft" not in gpu.Name:
                        gpus.append(gpu.Name)
                
                if gpus:
                    return ", ".join(gpus)
                else:
                    return "Unknown GPU"
            else:
                # For Linux/Mac, try using lspci or other methods
                try:
                    result = subprocess.run(['lspci'], capture_output=True, text=True)
                    vga_lines = [line for line in result.stdout.split('\n') if 'VGA' in line or 'Display' in line]
                    if vga_lines:
                        return vga_lines[0].split(':')[-1].strip()
                except:
                    pass
                    
                return "Unknown GPU"
                
        except Exception as e:
            return f"Unknown GPU (Error: {e})"
    
    def get_ram_info(self):
        """Get RAM information"""
        try:
            memory = psutil.virtual_memory()
            total_gb = round(memory.total / (1024**3), 2)
            return total_gb
            
        except Exception as e:
            return f"Unknown (Error: {e})"
    
    def get_storage_info(self):
        """Get storage information"""
        try:
            total_storage = 0
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    total_storage += usage.total
                except:
                    continue
            
            total_gb = round(total_storage / (1024**3), 2)
            return total_gb
            
        except Exception as e:
            return f"Unknown (Error: {e})"
    
    def get_os_info(self):
        """Get operating system information"""
        try:
            os_name = platform.system()
            os_version = platform.version()
            os_release = platform.release()
            
            if os_name == "Windows":
                return f"Windows {os_release}"
            else:
                return f"{os_name} {os_release}"
                
        except Exception as e:
            return f"Unknown OS (Error: {e})"
    
    def get_directx_info(self):
        """Get DirectX version (Windows only)"""
        try:
            if platform.system() == "Windows":
                # Try to get DirectX version from registry or dxdiag
                try:
                    result = subprocess.run(['dxdiag', '/t', 'dxdiag_output.txt'], 
                                          capture_output=True, text=True, timeout=30)
                    # This is a simplified approach
                    return "DirectX 12"  # Most modern Windows systems
                except:
                    return "DirectX (Version Unknown)"
            else:
                return "N/A (Non-Windows)"
                
        except Exception as e:
            return f"Unknown (Error: {e})"
    
    def get_system_specs(self):
        """Get system specifications for compatibility checking"""
        try:
            specs = {
                'cpu_score': self.get_cpu_score(),
                'gpu_score': self.get_gpu_score(),
                'ram': self.get_ram_info(),
                'storage': self.get_storage_info(),
                'os': self.get_os_info()
            }
            return specs
            
        except Exception as e:
            print(f"Error getting system specs: {e}")
            return {}
    
    def get_cpu_score(self):
        """Get a simplified CPU performance score"""
        try:
            # This is a very simplified scoring system
            # In reality, you'd want a comprehensive CPU database
            cores = psutil.cpu_count(logical=False)
            freq = psutil.cpu_freq()
            
            if freq:
                # Simple score based on cores and frequency
                score = cores * freq.max / 1000  # Simplified calculation
            else:
                score = cores * 2.5  # Assume 2.5GHz if frequency unknown
                
            return score
            
        except Exception as e:
            return 0
    
    def get_gpu_score(self):
        """Get a simplified GPU performance score"""
        try:
            # This is a very simplified scoring system
            # In reality, you'd want a comprehensive GPU database with benchmarks
            gpu_name = self.get_gpu_info().lower()
            
            # Simple scoring based on GPU names (very basic)
            if any(keyword in gpu_name for keyword in ['rtx 4090', 'rtx 4080']):
                return 100
            elif any(keyword in gpu_name for keyword in ['rtx 4070', 'rtx 4060']):
                return 85
            elif any(keyword in gpu_name for keyword in ['rtx 3080', 'rtx 3070']):
                return 80
            elif any(keyword in gpu_name for keyword in ['rtx 3060', 'gtx 1660']):
                return 65
            elif any(keyword in gpu_name for keyword in ['gtx 1050', 'gtx 1060']):
                return 50
            elif 'intel' in gpu_name:
                return 25
            else:
                return 40  # Default score for unknown GPUs
                
        except Exception as e:
            return 0
