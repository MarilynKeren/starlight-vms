from colorama import Fore, Style, Back
import os

class Visualizer:
    def __init__(self):
        self.terminal_width = 80
        
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def print_header(self, title):
        print(f"\n{Back.BLUE}{Fore.WHITE}{' ' * self.terminal_width}{Style.RESET_ALL}")
        print(f"{Back.BLUE}{Fore.WHITE}{title.center(self.terminal_width)}{Style.RESET_ALL}")
        print(f"{Back.BLUE}{Fore.WHITE}{' ' * self.terminal_width}{Style.RESET_ALL}\n")
        
    def display_memory_state(self, ram, page_table, current_page=None):
        print(f"\n{Fore.CYAN}╔════════════════════════ PHYSICAL MEMORY STATE ═══════════════════════╗{Style.RESET_ALL}")
        print(f"{Fore.CYAN}║{Style.RESET_ALL} {'Frame':<6} {'Page':<6} {'Load Time':<12} {'Last Used':<12} {'Status':<10} {Fore.CYAN}║{Style.RESET_ALL}")
        print(f"{Fore.CYAN}╠═══════════════════════════════════════════════════════════════════════╣{Style.RESET_ALL}")
        
        for i, frame in enumerate(ram.frames):
            page_num = frame["page_number"]
            status = f"{Fore.YELLOW}DIRTY{Style.RESET_ALL}" if frame["dirty"] else f"{Fore.GREEN}CLEAN{Style.RESET_ALL}"
            highlight = Fore.MAGENTA if page_num == current_page else ""
            
            if page_num is not None:
                print(f"{Fore.CYAN}║{Style.RESET_ALL} {highlight}{i:<6}{Style.RESET_ALL} {highlight}{page_num:<6}{Style.RESET_ALL} {highlight}{frame['load_time']:<12}{Style.RESET_ALL} {highlight}{frame['last_used']:<12}{Style.RESET_ALL} {status:<28} {Fore.CYAN}║{Style.RESET_ALL}")
            else:
                print(f"{Fore.CYAN}║{Style.RESET_ALL} {i:<6} {'-':<6} {'-':<12} {'-':<12} {Fore.RED}EMPTY{Style.RESET_ALL:<33} {Fore.CYAN}║{Style.RESET_ALL}")
                
        print(f"{Fore.CYAN}╚═══════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
        
    def display_page_table(self, page_table, current_page=None):
        print(f"\n{Fore.YELLOW}╔══════════════════════════ PAGE TABLE ═══════════════════════════╗{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}║{Style.RESET_ALL} {'Page':<6} {'Status':<10} {'Frame':<8} {'Dirty':<8} {'Swap Loc':<12} {Fore.YELLOW}║{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}╠═══════════════════════════════════════════════════════════════════╣{Style.RESET_ALL}")
        
        for page_num, entry in enumerate(page_table):
            highlight = Fore.MAGENTA if page_num == current_page else ""
            status = f"{Fore.GREEN}VALID{Style.RESET_ALL}" if entry.valid else f"{Fore.RED}INVALID{Style.RESET_ALL}"
            frame_info = str(entry.frame_number) if entry.valid else "-"
            dirty_info = f"{Fore.YELLOW}YES{Style.RESET_ALL}" if entry.dirty else "NO"
            swap_info = str(entry.swap_location) if entry.swap_location else "-"
            
            print(f"{Fore.YELLOW}║{Style.RESET_ALL} {highlight}{page_num:<6}{Style.RESET_ALL} {status:<18} {highlight}{frame_info:<8}{Style.RESET_ALL} {dirty_info:<14} {swap_info:<12} {Fore.YELLOW}║{Style.RESET_ALL}")
            
        print(f"{Fore.YELLOW}╚═══════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
        
    def display_tlb(self, tlb):
        print(f"\n{Fore.GREEN}╔════════════════════════════ TLB CACHE ═══════════════════════════╗{Style.RESET_ALL}")
        print(f"{Fore.GREEN}║{Style.RESET_ALL} {'Page':<8} {'Frame':<8} {'Hit Rate':<12} {'Size':<8} {Fore.GREEN}║{Style.RESET_ALL}")
        print(f"{Fore.GREEN}╠═══════════════════════════════════════════════════════════════════╣{Style.RESET_ALL}")
        
        for page, frame in tlb.cache.items():
            print(f"{Fore.GREEN}║{Style.RESET_ALL} {page:<8} {frame:<8} {'':<12} {'':<8} {Fore.GREEN}║{Style.RESET_ALL}")
            
        hit_rate = tlb.hit_rate()
        color = Fore.GREEN if hit_rate > 0.7 else Fore.YELLOW if hit_rate > 0.3 else Fore.RED
        print(f"{Fore.GREEN}║{Style.RESET_ALL} {'':<8} {'':<8} {color}{hit_rate:.2%}{Style.RESET_ALL:<12} {len(tlb.cache)}/{tlb.size:<8} {Fore.GREEN}║{Style.RESET_ALL}")
        print(f"{Fore.GREEN}╚═══════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
        
    def display_access_result(self, virtual_address, page_number, offset, result, tlb_hit, page_fault):
        print(f"\n{Back.WHITE}{Fore.BLUE} MEMORY ACCESS RESULT {Style.RESET_ALL}")
        print(f"Virtual Address: {Fore.CYAN}0x{virtual_address:04X}{Style.RESET_ALL}")
        print(f"Page Number: {Fore.CYAN}{page_number}{Style.RESET_ALL}, Offset: {Fore.CYAN}{offset}{Style.RESET_ALL}")
        
        if tlb_hit:
            print(f"TLB: {Fore.GREEN}HIT ✓{Style.RESET_ALL}")
        else:
            print(f"TLB: {Fore.YELLOW}MISS ✗{Style.RESET_ALL}")
            
        if page_fault:
            print(f"Page: {Fore.RED}FAULT ✗{Style.RESET_ALL} (Page not in RAM)")
        else:
            print(f"Page: {Fore.GREEN}VALID ✓{Style.RESET_ALL}")
            
        if result:
            print(f"Physical Address: {Fore.GREEN}0x{result:04X}{Style.RESET_ALL}")
            
    def display_statistics(self, stats, algorithm_name):
        print(f"\n{Back.MAGENTA}{Fore.WHITE} PERFORMANCE STATISTICS - {algorithm_name} {Style.RESET_ALL}")
        print(f"Total Memory Accesses: {Fore.CYAN}{stats['total_accesses']}{Style.RESET_ALL}")
        print(f"TLB Hits: {Fore.GREEN}{stats['tlb_hits']}{Style.RESET_ALL} ({stats['tlb_hit_rate']:.2%})")
        print(f"Page Faults: {Fore.RED}{stats['page_faults']}{Style.RESET_ALL} ({stats['page_fault_rate']:.2%})")
        print(f"Disk Reads (Swap-Ins): {Fore.YELLOW}{stats['swap_ins']}{Style.RESET_ALL}")
        print(f"Disk Writes (Swap-Outs): {Fore.YELLOW}{stats['swap_outs']}{Style.RESET_ALL}")