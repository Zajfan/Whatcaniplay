#!/usr/bin/env python3
"""
Enhanced Universal System Analyzer
Designed to work across all hardware configurations from low-end to high-end systems
"""

import psutil
import platform
import subprocess
import re
import json
from typing import Dict, Any, Optional

class UniversalSystemAnalyzer:
    """
    Universal system analyzer that adapts to any hardware configuration
    """
    
    def __init__(self):
        self.system_info = {}
        self.hardware_database = self._load_hardware_database()
        
    def _load_hardware_database(self) -> Dict[str, Any]:
        """Load hardware performance database for accurate scoring"""
        return {
            'cpu_benchmarks': {
                # Modern Intel CPUs
                'i9-13900k': 95, 'i9-12900k': 90, 'i7-13700k': 85, 'i7-12700k': 80,
                'i5-13600k': 75, 'i5-12600k': 70, 'i3-13100': 60, 'i3-12100': 55,
                # Modern AMD CPUs
                'ryzen 9 7900x': 95, 'ryzen 7 7700x': 85, 'ryzen 5 7600x': 75,
                'ryzen 9 5900x': 90, 'ryzen 7 5800x': 80, 'ryzen 5 5600x': 70,
                # Older but common CPUs
                'i7-10700k': 75, 'i7-9700k': 70, 'i7-8700k': 65, 'i5-10400': 60,
                'i5-9400': 55, 'i5-8400': 50, 'i3-10100': 45, 'fx-8350': 40,
                # Low-end/older CPUs
                'pentium': 25, 'celeron': 20, 'atom': 15
            },
            'gpu_benchmarks': {
                # High-end modern GPUs
                'rtx 4090': 100, 'rtx 4080': 95, 'rtx 4070': 85, 'rtx 4060': 70,
                'rtx 3080': 90, 'rtx 3070': 80, 'rtx 3060': 65, 'rtx 3050': 55,
                'rx 7900 xt': 95, 'rx 6800 xt': 85, 'rx 6700 xt': 75, 'rx 6600': 60,
                # Mid-range GPUs
                'gtx 1660': 60, 'gtx 1060': 50, 'gtx 1050': 40, 'rx 580': 55,
                'rx 570': 50, 'rx 560': 45, 'gtx 970': 45, 'gtx 960': 40,
                # Integrated graphics (most important for universal support)
                'iris xe': 45, 'uhd graphics 750': 35, 'uhd graphics 630': 30,
                'hd graphics 620': 25, 'hd graphics 4000': 20, 'hd graphics': 15,
                'radeon graphics': 30, 'vega 8': 40, 'vega 11': 45
            },
            'performance_tiers': {
                'ultra_high': {'cpu_min': 90, 'gpu_min': 90, 'ram_min': 32},
                'high': {'cpu_min': 70, 'gpu_min': 70, 'ram_min': 16},
                'medium': {'cpu_min': 50, 'gpu_min': 50, 'ram_min': 8},
                'low': {'cpu_min': 30, 'gpu_min': 30, 'ram_min': 4},
                'minimum': {'cpu_min': 20, 'gpu_min': 20, 'ram_min': 2}
            }
        }
    
    def get_system_performance_tier(self) -> str:
        """Determine what performance tier this system falls into"""
        specs = self.get_system_specs()
        
        cpu_score = specs.get('cpu_score', 0)
        gpu_score = specs.get('gpu_score', 0)
        ram_gb = specs.get('ram', 0)
        
        tiers = self.hardware_database['performance_tiers']
        
        for tier_name, requirements in tiers.items():
            if (cpu_score >= requirements['cpu_min'] and 
                gpu_score >= requirements['gpu_min'] and 
                ram_gb >= requirements['ram_min']):
                return tier_name
        
        return 'minimum'
    
    def get_enhanced_cpu_score(self) -> float:
        """Enhanced CPU scoring with comprehensive hardware detection"""
        try:
            cpu_name = self.get_cpu_info().lower()
            cores = psutil.cpu_count(logical=False) or 2
            logical_cores = psutil.cpu_count(logical=True) or 4
            freq = psutil.cpu_freq()
            
            # Try to match against known CPU benchmarks first
            for cpu_model, score in self.hardware_database['cpu_benchmarks'].items():
                if cpu_model in cpu_name:
                    # Adjust score based on actual specs if available
                    if freq and freq.max:
                        freq_multiplier = min(freq.max / 3000, 1.2)  # Cap at 20% boost
                        return score * freq_multiplier
                    return score
            
            # Fallback to heuristic scoring for unknown CPUs
            base_score = self._calculate_heuristic_cpu_score(cpu_name, cores, logical_cores, freq)
            
            return max(base_score, 15)  # Minimum score for any functioning CPU
            
        except Exception as e:
            print(f"CPU scoring error: {e}")
            return 30  # Safe default
    
    def _calculate_heuristic_cpu_score(self, cpu_name: str, cores: int, logical_cores: int, freq) -> float:
        """Calculate CPU score using heuristics when exact model isn't known"""
        # Base calculation
        if freq and freq.max:
            base_score = cores * freq.max / 1000
        else:
            base_score = cores * 2.5
        
        # Apply multipliers based on CPU family
        multiplier = 1.0
        
        # Intel processors
        if 'i9' in cpu_name:
            multiplier = 2.8
        elif 'i7' in cpu_name:
            if any(gen in cpu_name for gen in ['12', '13', '11', '10']):
                multiplier = 2.5
            elif any(gen in cpu_name for gen in ['9', '8', '7']):
                multiplier = 2.0
            else:
                multiplier = 1.5
        elif 'i5' in cpu_name:
            if any(gen in cpu_name for gen in ['12', '13', '11', '10']):
                multiplier = 2.0
            elif any(gen in cpu_name for gen in ['9', '8', '7']):
                multiplier = 1.5
            else:
                multiplier = 1.2
        elif 'i3' in cpu_name:
            if any(gen in cpu_name for gen in ['12', '13', '11', '10']):
                multiplier = 1.5
            else:
                multiplier = 1.0
        
        # AMD processors
        elif 'ryzen 9' in cpu_name:
            multiplier = 2.8
        elif 'ryzen 7' in cpu_name:
            multiplier = 2.5
        elif 'ryzen 5' in cpu_name:
            multiplier = 2.0
        elif 'ryzen 3' in cpu_name:
            multiplier = 1.5
        elif 'fx-' in cpu_name:
            multiplier = 1.0
        
        # Generic fallback based on core count
        else:
            if logical_cores >= 16:
                multiplier = 2.5
            elif logical_cores >= 8:
                multiplier = 2.0
            elif logical_cores >= 4:
                multiplier = 1.5
            else:
                multiplier = 1.0
        
        final_score = base_score * multiplier
        
        # Ensure reasonable minimums
        if logical_cores >= 8 and final_score < 60:
            final_score = 60
        elif logical_cores >= 4 and final_score < 40:
            final_score = 40
        elif logical_cores >= 2 and final_score < 25:
            final_score = 25
        
        return final_score
    
    def get_enhanced_gpu_score(self) -> float:
        """Enhanced GPU scoring with comprehensive hardware detection"""
        try:
            gpu_name = self.get_gpu_info().lower()
            
            # Try exact matches first
            for gpu_model, score in self.hardware_database['gpu_benchmarks'].items():
                if gpu_model in gpu_name:
                    return score
            
            # Fallback heuristic scoring
            return self._calculate_heuristic_gpu_score(gpu_name)
            
        except Exception as e:
            print(f"GPU scoring error: {e}")
            return 35  # Safe default
    
    def _calculate_heuristic_gpu_score(self, gpu_name: str) -> float:
        """Calculate GPU score using heuristics when exact model isn't known"""
        # High-end indicators
        if any(indicator in gpu_name for indicator in ['4090', '4080', '4070']):
            return 90
        elif any(indicator in gpu_name for indicator in ['3080', '3070', '3060']):
            return 70
        elif any(indicator in gpu_name for indicator in ['1660', '1060', '1050']):
            return 50
        elif any(indicator in gpu_name for indicator in ['rx 6', 'rx 7']):
            return 70
        elif any(indicator in gpu_name for indicator in ['rx 5', 'rx 580', 'rx 570']):
            return 55
        
        # Integrated graphics - be generous for universal compatibility
        elif 'iris xe' in gpu_name:
            return 45
        elif any(indicator in gpu_name for indicator in ['uhd 750', 'uhd graphics 750']):
            return 35
        elif 'uhd' in gpu_name:
            return 30
        elif any(indicator in gpu_name for indicator in ['vega 11', 'vega 8']):
            return 40
        elif 'intel' in gpu_name and 'hd' in gpu_name:
            return 25
        elif 'intel' in gpu_name:
            return 30
        elif 'amd' in gpu_name or 'radeon' in gpu_name:
            return 35
        
        # Unknown GPU - assume reasonable modern integrated graphics
        return 30
    
    def get_compatibility_recommendations(self, system_specs: Dict[str, Any]) -> Dict[str, str]:
        """Provide recommendations based on system performance tier"""
        tier = self.get_system_performance_tier()
        
        recommendations = {
            'ultra_high': {
                'suggestion': 'Your system can handle ANY game at maximum settings!',
                'suitable_games': 'All AAA titles, VR games, 4K gaming',
                'performance_note': 'Excellent performance expected'
            },
            'high': {
                'suggestion': 'Your system can handle most modern games at high settings.',
                'suitable_games': 'Most AAA titles, competitive games, streaming',
                'performance_note': 'Great performance expected'
            },
            'medium': {
                'suggestion': 'Your system can handle most games at medium settings.',
                'suitable_games': 'Most games released in the last 5 years',
                'performance_note': 'Good performance expected'
            },
            'low': {
                'suggestion': 'Your system works well with lighter games and older titles.',
                'suitable_games': 'Indie games, older AAA titles, esports games',
                'performance_note': 'Playable performance on appropriate games'
            },
            'minimum': {
                'suggestion': 'Your system is best suited for lightweight and older games.',
                'suitable_games': '2D games, retro games, browser games',
                'performance_note': 'Focus on games designed for lower-end hardware'
            }
        }
        
        return recommendations.get(tier, recommendations['minimum'])
    
    # Inherit all the existing methods from SystemAnalyzer
    def get_cpu_info(self):
        """Get CPU information"""
        try:
            if platform.system() == "Windows":
                result = subprocess.run(['wmic', 'cpu', 'get', 'name'], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')
                    for line in lines:
                        if line.strip() and 'Name' not in line:
                            return line.strip()
            else:
                # Linux/Mac implementation
                with open('/proc/cpuinfo', 'r') as f:
                    for line in f:
                        if 'model name' in line:
                            return line.split(':')[1].strip()
            
            return f"Unknown CPU ({psutil.cpu_count()} cores)"
            
        except Exception as e:
            return f"Unknown CPU ({psutil.cpu_count()} cores)"
    
    def get_gpu_info(self):
        """Get GPU information"""
        try:
            if platform.system() == "Windows":
                result = subprocess.run(['wmic', 'path', 'win32_VideoController', 'get', 'name'], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')
                    for line in lines:
                        if line.strip() and 'Name' not in line:
                            return line.strip()
            
            return "Unknown GPU"
            
        except Exception as e:
            return "Unknown GPU"
    
    def get_ram_info(self):
        """Get RAM information in GB"""
        try:
            ram_bytes = psutil.virtual_memory().total
            ram_gb = ram_bytes / (1024**3)
            return round(ram_gb, 2)
        except Exception as e:
            return 0
    
    def get_storage_info(self):
        """Get storage information in GB"""
        try:
            disk_usage = psutil.disk_usage('/')
            storage_gb = disk_usage.free / (1024**3)
            return round(storage_gb, 2)
        except Exception as e:
            return 0
    
    def get_os_info(self):
        """Get operating system information"""
        try:
            return f"{platform.system()} {platform.release()}"
        except Exception as e:
            return "Unknown OS"
    
    def get_system_info(self):
        """Get detailed system information"""
        try:
            self.system_info = {
                'cpu': self.get_cpu_info(),
                'gpu': self.get_gpu_info(),
                'ram': self.get_ram_info(),
                'storage': self.get_storage_info(),
                'os': self.get_os_info(),
                'performance_tier': self.get_system_performance_tier()
            }
            
            return self.system_info
            
        except Exception as e:
            print(f"Error getting system info: {e}")
            return {}
    
    def get_system_specs(self):
        """Get system specifications for compatibility checking"""
        try:
            specs = {
                'cpu_score': self.get_enhanced_cpu_score(),
                'gpu_score': self.get_enhanced_gpu_score(),
                'ram': self.get_ram_info(),
                'storage': self.get_storage_info(),
                'os': self.get_os_info(),
                'performance_tier': self.get_system_performance_tier()
            }
            return specs
            
        except Exception as e:
            print(f"Error getting system specs: {e}")
            return {
                'cpu_score': 30,
                'gpu_score': 30,
                'ram': 4,
                'storage': 50,
                'os': 'Unknown',
                'performance_tier': 'minimum'
            }

# For backwards compatibility, create an alias
SystemAnalyzer = UniversalSystemAnalyzer
