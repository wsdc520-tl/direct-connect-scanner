#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直连设备IP扫描工具
通过ARP缓存和快速ping扫描发现网线直连的设备
"""

import subprocess
import ipaddress
import threading
import time
import json
import sys
import io
from collections import defaultdict

# 修复编码问题
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def get_local_interfaces():
    """获取本地网络接口及其IP地址"""
    result = subprocess.run(['ipconfig', '/all'], 
                          capture_output=True, text=True, 
                          encoding='gbk', errors='ignore')
    
    interfaces = []
    current_if = None
    
    for line in result.stdout.split('\n'):
        line = line.strip()
        
        if 'Ethernet adapter' in line or 'VirtualBox Host-Only Network' in line:
            if current_if:
                interfaces.append(current_if)
            adapter_name = line.replace('Ethernet adapter ', '').replace(':', '')
            current_if = {'name': adapter_name, 'ip': '', 'subnet': '', 'mac': ''}
            
        elif 'IPv4 Address' in line and current_if:
            parts = line.split()
            for i, p in enumerate(parts):
                if p == ':':
                    current_if['ip'] = parts[i+1].strip()
                    
        elif 'Subnet Mask' in line and current_if:
            parts = line.split()
            for i, p in enumerate(parts):
                if p == ':':
                    current_if['subnet'] = parts[i+1].strip()
                    
        elif 'Physical Address' in line and current_if:
            parts = line.split()
            for i, p in enumerate(parts):
                if p == ':':
                    current_if['mac'] = parts[i+1].strip()
    
    if current_if:
        interfaces.append(current_if)
        
    return interfaces


def get_subnet_range(ip, subnet_mask):
    """计算网段范围"""
    try:
        network = ipaddress.IPv4Network(f"{ip}/{subnet_mask}", strict=False)
        hosts = [str(host) for host in network.hosts()]
        return hosts
    except:
        return []


def ping_host(host, results, timeout=1):
    """Ping单个主机"""
    try:
        result = subprocess.run(['ping', '-n', '1', '-w', '1000', host],
                              capture_output=True, text=True, timeout=2)
        if result.returncode == 0:
            results[host] = True
    except:
        pass


def scan_subnet_quick(interface, max_threads=50):
    """快速扫描子网"""
    ip = interface.get('ip', '')
    subnet = interface.get('subnet', '')
    
    if not ip or not subnet:
        return {'interface': '', 'ip': '', 'subnet': '', 'hosts': [], 'scan_time': '0.00s'}
        
    hosts = get_subnet_range(ip, subnet)
    if not hosts:
        return {'interface': '', 'ip': '', 'subnet': '', 'hosts': [], 'scan_time': '0.00s'}
    
    results = {}
    threads = []
    semaphore = threading.Semaphore(max_threads)
    
    def ping_with_semaphore(host):
        with semaphore:
            ping_host(host, results)
    
    start_time = time.time()
    
    # 启动所有线程
    for host in hosts:
        t = threading.Thread(target=ping_with_semaphore, args=(host,))
        threads.append(t)
        t.start()
    
    # 等待所有线程完成
    for t in threads:
        t.join(timeout=5)
    
    # 返回活跃主机
    active_hosts = [h for h, alive in results.items() if alive]
    elapsed = time.time() - start_time
    
    return {
        'interface': interface.get('name', ''),
        'ip': ip,
        'subnet': subnet,
        'hosts': active_hosts,
        'scan_time': f"{elapsed:.2f}s"
    }


def get_arp_cache():
    """获取ARP缓存表"""
    try:
        result = subprocess.run(['arp', '-a'], 
                              capture_output=True, text=True, 
                              encoding='gbk', errors='ignore')
        
        arp_entries = defaultdict(list)
        current_interface = None
        
        for line in result.stdout.split('\n'):
            line = line.strip()
            
            if 'Interface:' in line:
                parts = line.split('---')
                if len(parts) > 0:
                    current_interface = parts[0].replace('Interface:', '').strip()
                    
            elif current_interface and ('static' in line or 'dynamic' in line):
                parts = line.split()
                if len(parts) >= 3:
                    ip_addr = parts[0]
                    mac_addr = parts[1]
                    entry_type = parts[-1]
                    
                    arp_entries[current_interface].append({
                        'ip': ip_addr,
                        'mac': mac_addr,
                        'type': entry_type
                    })
                    
        return dict(arp_entries)
    except:
        return {}


def main():
    print("="*60)
    print("直连设备IP扫描工具")
    print("="*60)
    
    # 1. 获取网络接口
    print("\n正在获取网络接口信息...")
    interfaces = get_local_interfaces()
    
    if not interfaces:
        print("未找到网络接口")
        return
    
    print(f"找到 {len(interfaces)} 个网络接口:")
    for i, iface in enumerate(interfaces, 1):
        print(f"  {i}. {iface.get('name', 'Unknown')}")
        print(f"     IP: {iface.get('ip', 'N/A')}")
        print(f"     MAC: {iface.get('mac', 'N/A')}")
    
    # 2. 扫描每个网段
    print("\n开始扫描直连设备...")
    all_results = []
    
    for iface in interfaces:
        if iface.get('ip') and iface.get('subnet'):
            print(f"\n扫描接口: {iface.get('name', '')}")
            print(f"   IP: {iface.get('ip', '')}, 子网掩码: {iface.get('subnet', '')}")
            
            scan_result = scan_subnet_quick(iface)
            if scan_result['hosts']:
                print(f"   发现 {len(scan_result['hosts'])} 个活跃主机")
                for host in scan_result['hosts']:
                    print(f"      [{host}]")
            else:
                print(f"   未发现活跃主机")
                
            all_results.append(scan_result)
    
    # 3. 显示ARP缓存
    print("\n" + "="*60)
    print("ARP缓存表:")
    print("="*60)
    
    arp_cache = get_arp_cache()
    for interface, entries in arp_cache.items():
        print(f"\n接口: {interface}")
        for entry in entries:
            print(f"   IP: {entry['ip']:15s} MAC: {entry['mac']:17s} 类型: {entry['type']}")
    
    # 4. 总结
    print("\n" + "="*60)
    print("扫描总结:")
    print("="*60)
    
    total_devices = sum(len(r['hosts']) for r in all_results)
    print(f"总发现设备数: {total_devices}")
    
    for result in all_results:
        if result['hosts']:
            print(f"\n接口: {result['interface']}")
            print(f"  IP范围: {result['ip']}/{result['subnet']}")
            print(f"  活跃设备: {len(result['hosts'])} 个")
            print(f"  扫描耗时: {result['scan_time']}")
            for device in result['hosts']:
                print(f"    [{device}]")
    
    print("\n" + "="*60)
    print("扫描完成!")
    print("="*60)


if __name__ == "__main__":
    main()
