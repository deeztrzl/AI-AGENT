"""
AI Agent Core Module
Menangani logika agent, parsing perintah, dan komunikasi dengan OpenRouter API
"""

import json
import requests
from typing import Tuple, Optional
from tools import (
    read_file,
    summarize_text,
    extract_keywords,
    file_statistics,
    search_in_file
)
from utils import clean_text, extract_file_path

class AIAgent:
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.model = "gpt-4o-mini"
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"
        self.conversation_history = []
        
        self.available_tools = {
            "read_file": read_file,
            "summarize_text": summarize_text,
            "extract_keywords": extract_keywords,
            "file_statistics": file_statistics,
            "search_in_file": search_in_file
        }
    
    def _build_system_prompt(self):
        """Build system prompt untuk AI model"""
        return """Anda adalah AI Agent yang membantu user menganalisis dokumen.
        
Anda memiliki akses ke tools berikut:
1. read_file(path) - Membaca file (.txt, .pdf, .docx)
2. summarize_text(text) - Meringkas teks
3. extract_keywords(text) - Ekstrak keyword penting
4. file_statistics(text) - Analisis statistik file
5. search_in_file(keyword, text) - Cari kata kunci dalam teks

Ketika user memberi perintah:
- Pahami intent user
- Tentukan tool mana yang diperlukan
- Berikan penjelasan yang jelas dan helpful

Jawaban Anda harus:
- Ringkas dan langsung ke pokok
- Menggunakan Bahasa Indonesia
- Memberikan hasil yang jelas dan terstruktur
- Jika menggunakan tool, jelaskan hasil dengan baik"""
    
    def _call_openrouter_api(self, messages: list) -> str:
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 1500
            }
            
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                raise Exception(f"API Error ({response.status_code}): {error_msg}")
            
            result = response.json()
            return result['choices'][0]['message']['content']
            
        except requests.exceptions.Timeout:
            raise Exception("API request timeout. Coba lagi nanti.")
        except requests.exceptions.ConnectionError:
            raise Exception("Koneksi ke OpenRouter API gagal. Pastikan internet aktif.")
        except Exception as e:
            raise Exception(f"Error calling OpenRouter API: {str(e)}")
    
    def _determine_tool_and_params(self, user_message: str, last_file_path: Optional[str]) -> Tuple[Optional[str], dict]:
        msg_lower = user_message.lower()
        
        file_path = extract_file_path(user_message)
        if not file_path and last_file_path:
            file_path = last_file_path
        
        if any(word in msg_lower for word in ['ringkas', 'ringkasan', 'summary', 'summarize']):
            return "summarize", {"file_path": file_path, "message": user_message}
        
        elif any(word in msg_lower for word in ['keyword', 'poin penting', 'points', 'extract']):
            return "keywords", {"file_path": file_path, "message": user_message}
        
        elif any(word in msg_lower for word in ['statistik', 'statistics', 'stats', 'analisis file']):
            return "statistics", {"file_path": file_path, "message": user_message}
        
        elif any(word in msg_lower for word in ['cari', 'search', 'find', 'mencari']):
            parts = user_message.split()
            keyword = " ".join(parts[1:]) if len(parts) > 1 else ""
            return "search", {"file_path": file_path, "keyword": keyword}
        
        elif any(word in msg_lower for word in ['baca', 'read', 'tampilkan', 'show']):
            return "read", {"file_path": file_path}
        
        return None, {"message": user_message}
    
    def _execute_tool(self, tool_name: str, params: dict, last_file_path: Optional[str]) -> Tuple[str, Optional[str], Optional[str]]:
        try:
            file_path = params.get("file_path", last_file_path)
            
            if tool_name == "read":
                if not file_path:
                    return "Path file tidak ditemukan. Gunakan format: Baca [path_file]", None, last_file_path
                
                content = read_file(file_path)
                return f"[FILE] Isi File:\n\n{content}", "read_file", file_path
            
            elif tool_name == "summarize":
                if not file_path:
                    return "Path file tidak ditemukan. Gunakan format: Ringkas [path_file]", None, last_file_path
                
                content = read_file(file_path)
                summary = summarize_text(content)
                
                explanation_prompt = f"""Anda adalah seorang analis dokumen profesional. Saya memberikan ringkasan dari sebuah file, dan saya ingin Anda memberikan penjelasan DETAIL dan COMPREHENSIVE tentang isinya.

RINGKASAN FILE:
{summary}

INSTRUKSI:
1. Jelaskan SECARA DETAIL apa inti/topik utama file ini
2. Uraikan SEMUA poin-poin penting yang ada dalam file
3. Berikan konteks dan latar belakang jika relevan
4. Jelaskan hubungan antar poin-poin penting tersebut
5. Tambahkan insight atau analisis mendalam tentang konten
6. Format dengan jelas menggunakan bullet points atau paragraph yang terstruktur


Berikan penjelasan yang LENGKAP, TERSTRUKTUR, dan MUDAH DIPAHAMI."""
                
                try:
                    response = self._call_openrouter_api([{"role": "user", "content": explanation_prompt}])
                    return response, "summarize_text", file_path
                except:
                    return f"[SUMMARY] Ringkasan:\n\n{summary}", "summarize_text", file_path
            
            elif tool_name == "keywords":
                if not file_path:
                    return "Path file tidak ditemukan. Gunakan format: Keywords [path_file]", None, last_file_path
                
                content = read_file(file_path)
                keywords = extract_keywords(content)
                keywords_text = ", ".join(keywords)
                return f"[KEYWORDS] Keyword Penting:\n\n{keywords_text}", "extract_keywords", file_path
            
            elif tool_name == "statistics":
                if not file_path:
                    return "Path file tidak ditemukan. Gunakan format: Statistik [path_file]", None, last_file_path
                
                content = read_file(file_path)
                stats = file_statistics(content)
                
                stats_text = f"""[STATS] Statistik File:
==============================
• Jumlah Kata: {stats['word_count']} kata
• Jumlah Paragraf: {stats['paragraph_count']} paragraf
• Waktu Baca Estimasi: {stats['reading_time']} menit
• Kalimat Terpanjang: {stats['longest_sentence'][:100]}...
=============================="""
                
                return stats_text, "file_statistics", file_path
            
            elif tool_name == "search":
                if not file_path:
                    return "Path file tidak ditemukan. Gunakan format: Cari [keyword]", None, last_file_path
                
                keyword = params.get("keyword", "")
                if not keyword:
                    return "Keyword tidak ditemukan. Gunakan format: Cari [keyword]", None, last_file_path
                
                content = read_file(file_path)
                results = search_in_file(keyword, content)
                
                if not results:
                    return f"[!] Tidak ada hasil untuk kata kunci '{keyword}'", "search_in_file", file_path
                
                results_text = f"[SEARCH] Hasil pencarian untuk '{keyword}':\n\n"
                for i, sentence in enumerate(results, 1):
                    results_text += f"{i}. {sentence}\n"
                
                return results_text, "search_in_file", file_path
            
            return "Tool tidak dikenali", None, last_file_path
            
        except FileNotFoundError:
            return f"[!] File tidak ditemukan: {file_path}", None, last_file_path
        except Exception as e:
            return f"[!] Error saat menjalankan tool: {str(e)}", None, last_file_path
    
    def process_user_message(self, user_message: str, last_file_path: Optional[str] = None) -> Tuple[str, Optional[str], Optional[str]]:
        """
        Process user message dan return AI response
        
        Args:
            user_message: Input dari user
            last_file_path: Path file terakhir yang diproses
            
        Returns:
            Tuple of (response, tool_used, updated_file_path)
        """
        # Tambahkan ke conversation history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        tool_name, params = self._determine_tool_and_params(user_message, last_file_path)
        
        if tool_name:
            tool_result, tool_used, updated_path = self._execute_tool(tool_name, params, last_file_path)
            self.conversation_history.append({
                "role": "assistant",
                "content": tool_result
            })
            return tool_result, tool_used, updated_path
        
        else:
            messages = [
                {"role": "system", "content": self._build_system_prompt()}
            ]
            
            messages.extend(self.conversation_history)
            
            try:
                response = self._call_openrouter_api(messages)
                self.conversation_history.append({
                    "role": "assistant",
                    "content": response
                })
                return response, None, last_file_path
            except Exception as e:
                return f"Maaf, terjadi error: {str(e)}", None, last_file_path
