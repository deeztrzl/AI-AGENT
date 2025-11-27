"""
AI Agent CLI Application
Main entry point untuk Terminal-based AI Agent
"""

import os
from colorama import Fore, Back, Style, init
from agent import AIAgent

init(autoreset=True)

OPENROUTER_API_KEY = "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"

def print_welcome():
    """Tampilkan pesan sambutan"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}  [*] AI AGENT - TERMINAL CLI APPLICATION")
    print(f"{Fore.CYAN}{'='*60}")
    print(f"{Fore.YELLOW}Commands tersedia:")
    print(f"{Fore.YELLOW}  • Ringkas file [path] → Meringkas isi file")
    print(f"{Fore.YELLOW}  • Cari [keyword] → Cari kata kunci di file terakhir")
    print(f"{Fore.YELLOW}  • Keywords [path] → Ekstrak keyword penting")
    print(f"{Fore.YELLOW}  • Statistik [path] → Analisis statistik file")
    print(f"{Fore.YELLOW}  • Baca [path] → Tampilkan isi file")
    print(f"{Fore.YELLOW}  • Keluar → Tutup aplikasi")
    print(f"{Fore.CYAN}{'='*60}\n")

def print_user_input(message):
    """Tampilkan input user dengan warna hijau"""
    print(f"{Fore.GREEN}You: {message}{Style.RESET_ALL}")

def print_ai_response(message):
    """Tampilkan response AI dengan warna putih dan robot icon"""
    robot_icon = "PDF ASSISTANT"
    print(f"{Fore.CYAN}{robot_icon}{Style.RESET_ALL} {Fore.WHITE}{message}{Style.RESET_ALL}")

def print_error(message):
    """Tampilkan error message dengan warna merah"""
    print(f"{Fore.RED}[!] Error: {message}{Style.RESET_ALL}")

def print_success(message):
    """Tampilkan success message dengan warna hijau"""
    print(f"{Fore.GREEN}[+] {message}{Style.RESET_ALL}")

def main():
    agent = AIAgent(api_key=OPENROUTER_API_KEY)
    
    print_welcome()
    
    last_file_path = None
    
    while True:
        try:
            user_input = input(f"{Fore.GREEN}You: {Style.RESET_ALL}").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['keluar', 'exit', 'quit', 'q']:
                print(f"{Fore.CYAN}Terima kasih! Sampai jumpa!{Style.RESET_ALL}")
                break
            
            print()
            print(f"{Fore.CYAN}Processing...{Style.RESET_ALL}")
            
            response, tool_used, last_file_path = agent.process_user_message(
                user_input, 
                last_file_path
            )
            
            print()
            print_ai_response(response)
            
            if tool_used:
                print(f"{Fore.BLUE}[Tool used: {tool_used}]{Style.RESET_ALL}")
            
            print()
            
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[*] Aplikasi dihentikan oleh user.{Style.RESET_ALL}")
            break
        except Exception as e:
            print_error(str(e))
            print()

if __name__ == "__main__":
    main()
