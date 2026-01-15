#!/usr/bin/env python3
"""
JOJO'S BIZARRE INSTAGRAM ADVENTURE
El Stand del Crecimiento Social con HTML Parsing

MODOS DE USO:
-------------
1. Modo Interactivo (Normal):
   python jojo_insta_bot.py
   
2. Modo Automático N8N:
   python jojo_insta_bot.py --auto <target>
   - Ejecuta comparador primero
   - Si balance OK (diferencia >= 12), sigue 12 usuarios
   - Exit code: 0 = éxito, 1 = no ejecutó
   
3. Solo Comparador:
   python jojo_insta_bot.py --comparador
   - Solo verifica si puede seguir más
   - Exit code: 0 = puede seguir, 1 = no puede

INTEGRACIÓN N8N:
----------------
1. Nodo Schedule Trigger (diario a las 10am por ejemplo)
2. Nodo Execute Command:
   Command: python jojo_insta_bot.py --auto target_username
3. Nodo IF para checkear exit code
4. Notificación de resultado

BALANCE:
--------
El comparador verifica: seguidores - siguiendo >= 12
Esto asegura que después de seguir 12, mantienes balance positivo
"""

import json
import time
import random
import logging
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import sys
import os
import re

# ey config de logging bien jojo -bynd
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [STAND MASTER] %(message)s',
    handlers=[
        logging.FileHandler('stand_activity.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class StandPower:
    """El Stand principal - tu poder de seguir usuarios"""
    
    def __init__(self):
        self.users_followed = self._load_stand_data()
        self.stand_energy = 100  # ey energia del stand -bynd
        self.ora_counter = 0  # chintrolas contador de oras -bynd
        self.is_requiem = False  # q chidoteee modo requiem -bynd
        
    def _load_stand_data(self) -> Dict:
        """ey carga los datos de usuarios seguidos -bynd"""
        data_path = Path("stand_users.json")
        if data_path.exists():
            with open(data_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_stand_data(self):
        """aaa guarda la info del stand -bynd"""
        with open("stand_users.json", 'w', encoding='utf-8') as f:
            json.dump(self.users_followed, f, indent=2, ensure_ascii=False, default=str)
    
    def is_already_followed(self, username: str) -> bool:
        """chintrolas verifica si ya seguimos a este usuario -bynd"""
        return username in self.users_followed
    
    def check_old_stand_users(self):
        """ey revisa usuarios viejos de hace 2 semanas -bynd"""
        logger.info("🔍 Revisando Stand Users antiguos...")
        to_unfollow = []
        
        for user, data in list(self.users_followed.items()):
            # chintrolas solo revisar usuarios activos -bynd
            if data.get('status') != 'active':
                continue
                
            follow_date = datetime.fromisoformat(data['followed_at'])
            if datetime.now() - follow_date > timedelta(days=5):
                logger.warning(f"⚠️ Usuario {user} lleva 2 semanas sin actividad")
                to_unfollow.append(user)
        
        return to_unfollow
    
    def add_stand_user(self, username: str):
        """aaa añade un nuevo usuario al stand -bynd"""
        stand_names = ['Star Platinum', 'The World', 'Gold Experience', 
                      'Crazy Diamond', 'King Crimson', 'Silver Chariot']
        
        self.users_followed[username] = {
            'followed_at': datetime.now().isoformat(),
            'status': 'active',
            'stand_type': random.choice(stand_names)
        }
        self._save_stand_data()
        logger.info(f"⭐ Nuevo Stand User {username} añadido")


class HTMLParser:
    """q chidoteee clase para parsear HTML de instagram -bynd"""
    
    @staticmethod
    def is_valid_username(username: str) -> bool:
        """aaa valida que el username sea correcto -bynd"""
        if not username or len(username) < 1 or len(username) > 30:
            return False
        
        # chintrolas regex para username de instagram -bynd
        # ey solo letras numeros puntos y guiones bajos -bynd
        pattern = r'^[a-zA-Z0-9._]+$'
        
        if not re.match(pattern, username):
            return False
        
        # q chidoteee no puede empezar o terminar con punto -bynd
        if username.startswith('.') or username.endswith('.'):
            return False
        
        return True
    
    @staticmethod
    def extract_username_from_element(element, driver) -> Optional[str]:
        """ey extrae username de un elemento HTML -bynd"""
        try:
            # aaa metodo 1 buscar link de perfil en el contenedor -bynd
            try:
                # chintrolas subir varios niveles para agarrar toda la fila -bynd
                parent = element.find_element("xpath", "./ancestor::div[contains(@class, 'x1dm5mii')] | ./ancestor::div[3]")
                
                # q chidoteee buscar todos los links en ese contenedor -bynd
                links = parent.find_elements("tag name", "a")
                
                for link in links:
                    href = link.get_attribute("href")
                    if href and "/" in href:
                        # ey extraer username del href -bynd
                        parts = href.rstrip('/').split('/')
                        if len(parts) > 0:
                            username = parts[-1]
                            
                            # chintrolas validar que sea username valido -bynd
                            if HTMLParser.is_valid_username(username):
                                # aaa evitar urls de explore tagged etc -bynd
                                if username not in ['explore', 'reels', 'direct', 'tagged', 'p', 'reel', 'tv']:
                                    return username
            except:
                pass
            
            # aaa metodo 2 buscar por texto visible -bynd
            try:
                # chintrolas buscar spans o divs con el username -bynd
                parent = element.find_element("xpath", "./ancestor::div[4]")
                
                # ey buscar elementos con clase que contenga username -bynd
                text_elements = parent.find_elements("xpath", ".//span[contains(@class, '_ap3a')] | .//span[contains(@dir, 'auto')]")
                
                for elem in text_elements:
                    text = elem.text.strip()
                    if text and HTMLParser.is_valid_username(text):
                        return text
                        
            except:
                pass
            
            # chintrolas metodo 3 buscar en todo el parent -bynd
            try:
                parent = element.find_element("xpath", "./ancestor::div[5]")
                all_text = parent.text
                
                # q chidoteee buscar patrones de username en el texto -bynd
                lines = all_text.split('\n')
                for line in lines:
                    line = line.strip()
                    if HTMLParser.is_valid_username(line):
                        # ey ignorar palabras comunes que no son usernames -bynd
                        if line.lower() not in ['follow', 'seguir', 'following', 'siguiendo', 'message', 'mensaje']:
                            return line
                            
            except:
                pass
            
            return None
            
        except Exception as e:
            logger.error(f"💥 Error extrayendo username: {e}")
            return None
    
    @staticmethod
    def find_follow_buttons(driver) -> List:
        """aaa encuentra todos los botones Follow visibles -bynd"""
        try:
            # chintrolas buscar por texto visible Follow o Seguir -bynd
            buttons = driver.find_elements("xpath", 
                "//button[.//div[text()='Follow' or text()='Seguir']]")
            
            return buttons
            
        except Exception as e:
            return []


class SpeedwagonFoundation:
    """ey la fundacion speedwagon controla los limites -bynd"""
    
    def __init__(self):
        self.daily_limit = 12  # chintrolas limite diario conservador -bynd
        self.session_limit = 12  # q chidoteee 12 por sesion -bynd
        self.hamon_energy = 100  # aaa energia de hamon -bynd
        self.current_follows = 0
        self.session_follows = 0  # ey contador de la sesion actual -bynd
        self.last_follow_time = None
        
    def can_follow(self) -> bool:
        """aaa checa si podemos seguir a alguien -bynd"""
        # chintrolas check del limite de sesion -bynd
        if self.session_follows >= self.session_limit:
            logger.error("🚫 ¡LÍMITE DE SESIÓN ALCANZADO!")
            return False
            
        if self.current_follows >= self.daily_limit:
            logger.error("🚫 ¡LÍMITE DIARIO ALCANZADO!")
            return False
        
        # ey si el ultimo follow fue hoy contamos -bynd
        if self.last_follow_time and self.last_follow_time.date() == datetime.now().date():
            return self.current_follows < self.daily_limit
        
        # chintrolas nuevo dia resetear contador -bynd
        if self.last_follow_time and self.last_follow_time.date() < datetime.now().date():
            logger.info("🌅 Nuevo día - Reset de límites")
            self.current_follows = 0
        
        return True
    
    def use_hamon(self):
        """ey usa hamon para seguir a alguien -bynd"""
        self.current_follows += 1
        self.session_follows += 1  # aaa incrementar contador de sesion -bynd
        self.last_follow_time = datetime.now()
        self.hamon_energy -= 2
        
        # aaa limite por sesion -bynd
        if self.hamon_energy <= 0:
            logger.critical("💀 ¡SIN ENERGÍA HAMON! Sesión terminada")
            return False
        
        return True
    
    def reset_session(self):
        """chintrolas resetea el contador de sesion -bynd"""
        self.session_follows = 0
        self.hamon_energy = 100
    
    def get_wait_time(self) -> float:
        """ey tiempo de espera entre acciones -bynd"""
        # chintrolas conservador alrededor de 8 minutos -bynd
        base = random.uniform(420, 540)  # q chidoteee 7-9 minutos -bynd
        variation = random.choice([-30, 0, 30, 60])
        return max(400, base + variation)  # aaa minimo 6.5 minutos -bynd


class JojoBot:
    """El Bot Stand Master - interfaz con Instagram"""
    
    def __init__(self):
        self.stand = StandPower()
        self.speedwagon = SpeedwagonFoundation()
        self.driver = None
        self.session_active = False
        self.html_parser = HTMLParser()
        self.cookies_file = Path("instagram_cookies.pkl")  # aaa archivo de cookies -bynd
        
    def _save_cookies(self):
        """chintrolas guarda las cookies de la sesion -bynd"""
        try:
            import pickle
            cookies = self.driver.get_cookies()
            with open(self.cookies_file, 'wb') as f:
                pickle.dump(cookies, f)
            logger.info("✅ Cookies guardadas")
            print("💾 Sesión guardada para la próxima vez")
        except Exception as e:
            logger.error(f"💥 Error guardando cookies: {e}")
    
    def _load_cookies(self):
        """ey carga cookies guardadas -bynd"""
        try:
            import pickle
            if not self.cookies_file.exists():
                logger.info("🔍 No hay cookies guardadas")
                return False
            
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            
            # q chidoteee agregar cada cookie al driver -bynd
            for cookie in cookies:
                try:
                    self.driver.add_cookie(cookie)
                except Exception as e:
                    logger.debug(f"Cookie no válida: {e}")
            
            logger.info("✅ Cookies cargadas")
            return True
        except Exception as e:
            logger.error(f"💥 Error cargando cookies: {e}")
            return False
        
    def awaken_stand(self):
        """ey despertar el stand - iniciar sesion -bynd"""
        print("\n" + "╔" * 60)
        print("⭐ BIENVENIDO A LA AVENTURA BIZARRA DE INSTAGRAM")
        print("╔" * 60)
        print("⚠️  ADVERTENCIA: ESTA ES UNA AVENTURA PELIGROSA")
        print("⚠️  O CONSEGUIRÁS UN STAND O TE BANEARÁN...")
        print("\nElige tu camino, Stand User:")
        print("1. 🌟 Manual Stand Mode (Sesión MANUAL)")
        print("2. 🔧 Automatic Stand (Experimental)")
        print("3. 🏃 Nigerundayo! (Huir)")
        
        choice = input("\nTu elección [1-3]: ").strip()
        
        if choice == "3":
            print("\n🏃 ¡NIGERUNDAYO, SMOKEY!")
            sys.exit(0)
            
        elif choice == "2":
            return self._setup_automatic_stand()
            
        elif choice == "1":
            print("\n" + "⭐" * 30)
            print("INSTRUCCIONES DEL STAND MANUAL:")
            print("1. Abre tu navegador MANUALMENTE")
            print("2. Ve a https://instagram.com")
            print("3. Inicia sesión MANUALMENTE")
            print("4. Mantén la ventana ABIERTA")
            print("5. Presiona Enter cuando estés listo")
            print("⭐" * 30)
            input("\nPresiona Enter cuando hayas iniciado sesión...")
            return True
            
        return False
    
    def _setup_automatic_stand(self):
        """q chidoteee configura el stand automatico con firefox -bynd"""
        try:
            from selenium import webdriver
            from selenium.webdriver.firefox.options import Options
            
            logger.info("🔧 Configurando Stand Automático con Firefox...")
            
            options = Options()
            
            # aaa configuraciones para parecer humano con firefox -bynd
            options.set_preference("dom.webdriver.enabled", False)
            options.set_preference("useAutomationExtension", False)
            options.set_preference("dom.webnotifications.enabled", False)
            
            # ey user agent custom para firefox -bynd
            options.set_preference("general.useragent.override", 
                "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0")
            
            try:
                self.driver = webdriver.Firefox(options=options)
                
                logger.info("✅ Stand Firefox preparado")
                self.session_active = True
                
                # ey abrir instagram -bynd
                self.driver.get("https://instagram.com")
                time.sleep(2)
                
                # chintrolas intentar cargar cookies -bynd
                cookies_loaded = self._load_cookies()
                
                if cookies_loaded:
                    print("\n" + "🪪" * 30)
                    print("COOKIES ENCONTRADAS - INTENTANDO AUTO-LOGIN")
                    print("🪪" * 30)
                    
                    # aaa refrescar para aplicar cookies -bynd
                    self.driver.refresh()
                    time.sleep(3)
                    
                    # q chidoteee verificar si funciono el auto-login -bynd
                    try:
                        # chintrolas buscar elementos que indican sesion activa -bynd
                        self.driver.find_element("xpath", "//a[@href='/']//img | //svg[@aria-label='Home']")
                        print("✅ ¡AUTO-LOGIN EXITOSO! Ya estás dentro")
                        print("⭐ No necesitas iniciar sesión de nuevo")
                        input("\nPresiona Enter para continuar...")
                        return True
                    except:
                        print("⚠️  Cookies expiradas, necesitas iniciar sesión")
                
                # ey si no hay cookies o expiraron pedir login manual -bynd
                print("\n" + "🎭" * 30)
                print("FIREFOX ABIERTO - INICIA SESIÓN MANUALMENTE")
                print("1. Inicia sesión con tu cuenta")
                print("2. Espera a que cargue el feed")
                print("3. Vuelve a esta terminal")
                print("🎭" * 30)
                input("\nPresiona Enter después de iniciar sesión...")
                
                # aaa guardar cookies despues del login -bynd
                self._save_cookies()
                
                return True
                
            except Exception as e:
                logger.error(f"💥 Error al iniciar Firefox: {e}")
                print("\n⚠️  Instala GeckoDriver para Firefox:")
                print("   sudo pacman -S firefox geckodriver")
                print("   O en Ubuntu/Debian:")
                print("   sudo apt install firefox-geckodriver")
                print("\nO usa el método MANUAL (opción 1)")
                return False
                
        except ImportError:
            logger.error("💥 Selenium no instalado")
            print("\n📦 Instala Selenium primero:")
            print("   pip install selenium")
            return False
    
    def watch_reels_like_human(self, duration_minutes: int = 5):
        """q chidoteee ver reels para parecer humano -bynd"""
        if not self.driver:
            logger.error("💥 Firefox no está inicializado")
            return
        
        print(f"\n🎬 MODO REELS ACTIVADO - {duration_minutes} minutos")
        print("⭐ Scrolleando reels como Stand User normal...")
        
        try:
            # ey ir a la pagina de reels -bynd
            self.driver.get("https://www.instagram.com/reels/")
            time.sleep(random.uniform(3, 5))
            
            end_time = time.time() + (duration_minutes * 60)
            reels_watched = 0
            
            while time.time() < end_time:
                # aaa scroll hacia abajo para ver siguiente reel -bynd
                self.driver.execute_script("window.scrollBy(0, window.innerHeight);")
                
                # chintrolas tiempo aleatorio viendo el reel -bynd
                watch_time = random.uniform(8, 25)  # ey entre 8 y 25 segundos -bynd
                print(f"   👀 Viendo reel #{reels_watched + 1} por {watch_time:.1f}s...")
                time.sleep(watch_time)
                
                reels_watched += 1
                
                # q chidoteee a veces dar like aleatoriamente -bynd
                if random.random() < 0.15:  # aaa 15% de chance -bynd
                    try:
                        # chintrolas buscar boton de like -bynd
                        like_buttons = self.driver.find_elements("xpath", 
                            "//span[contains(@class, 'x1rg5ohu')]//div[@role='button']")
                        if like_buttons:
                            like_buttons[0].click()
                            print("   ❤️  ORA! Le diste like")
                            time.sleep(random.uniform(1, 2))
                    except:
                        pass
                
                # ey pausa ocasional como humano -bynd
                if reels_watched % 5 == 0:
                    pause = random.uniform(10, 20)
                    print(f"   ⏸️  Pausa humana: {pause:.1f}s")
                    time.sleep(pause)
            
            print(f"\n✅ Sesión de reels completada: {reels_watched} reels vistos")
            
        except Exception as e:
            logger.error(f"💥 Error viendo reels: {e}")
            print("⚠️  Error en modo reels, continuando...")
    
    def ora_ora_target(self, target: str):
        """ey ataca un objetivo con ora ora ora -bynd"""
        if not self.session_active:
            logger.error("🚫 Stand no está activo")
            return
        
        print(f"\n🎯 OBJETIVO: {target.upper()}")
        print("⭐ Preparando Stand Rush...")
        
        # aaa metodo manual el usuario debe hacer scroll -bynd
        print("\n" + "🔥" * 40)
        print("MODO STAND RUSH HTML PARSING ACTIVADO")
        print("🔥" * 40)
        print(f"\n1. Ve MANUALMENTE a: https://instagram.com/{target}/followers/")
        print("2. Haz scroll LENTAMENTE hacia abajo")
        print("3. El Stand parseará el HTML directamente")
        print("4. Se detendrá al alcanzar el límite ({self.speedwagon.session_limit})")
        print("5. Evitará usuarios ya seguidos del JSON")
        print("\n⚠️  Mantén el navegador VISIBLE")
        print("🔥" * 40)
        
        input("\nPresiona Enter cuando estés en la página de seguidores...")
        
        self._manual_stand_rush_html()
    
    def _manual_stand_rush_html(self):
        """chintrolas incursion con HTML parsing -bynd"""
        if not self.driver:
            logger.error("💥 Firefox no está inicializado")
            return
        
        try:
            from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
        except ImportError:
            logger.error("💥 Problema con Selenium")
            return
        
        print("\n🎭 MODO STAND RUSH ACTIVADO")
        
        max_session_follows = self.speedwagon.session_limit  # q chidoteee 12 -bynd
        
        print(f"🎯 Límite: {max_session_follows} usuarios")
        print(f"📊 Progreso: 0/{max_session_follows}\n")
        
        skipped_count = 0  # aaa contador de usuarios ya seguidos -bynd
        failed_attempts = 0  # chintrolas contador de intentos fallidos -bynd
        max_failed = 5  # ey maximo de fallos antes de hacer scroll grande -bynd
        
        # aaa encontrar el contenedor scrolleable -bynd
        try:
            scroll_container = self.driver.find_element("xpath", "//div[@role='dialog']//div[contains(@style, 'overflow')]")
        except:
            scroll_container = None
        
        while (self.speedwagon.session_follows < max_session_follows and 
               self.speedwagon.can_follow()):
            
            current = self.speedwagon.session_follows + 1
            
            try:
                # q chidoteee buscar botones Follow con HTML parsing -bynd
                buttons = self.html_parser.find_follow_buttons(self.driver)
                
                if not buttons:
                    failed_attempts += 1
                    
                    # chintrolas scroll en el contenedor correcto -bynd
                    if scroll_container:
                        self.driver.execute_script("arguments[0].scrollBy(0, 150);", scroll_container)
                    else:
                        self.driver.execute_script("window.scrollBy(0, 150);")
                    
                    time.sleep(random.uniform(2, 3))
                    
                    if failed_attempts >= max_failed:
                        if scroll_container:
                            self.driver.execute_script("arguments[0].scrollBy(0, 400);", scroll_container)
                        else:
                            self.driver.execute_script("window.scrollBy(0, 400);")
                        failed_attempts = 0
                        time.sleep(3)
                    
                    continue
                
                # chintrolas resetear contador de fallos -bynd
                failed_attempts = 0
                
                # ey tomar el primer boton -bynd
                follow_button = buttons[0]
                
                # aaa extraer username del HTML -bynd
                username = self.html_parser.extract_username_from_element(follow_button, self.driver)
                
                # ey si no se pudo extraer username usar fallback -bynd
                if not username:
                    username = f"stand_user_{random.randint(1000, 9999)}"
                
                # chintrolas verificar si ya lo seguimos -bynd
                if self.stand.is_already_followed(username):
                    skipped_count += 1
                    
                    # ey hacer scroll suave para buscar siguiente -bynd
                    if scroll_container:
                        self.driver.execute_script("arguments[0].scrollBy(0, 80);", scroll_container)
                    else:
                        self.driver.execute_script("window.scrollBy(0, 80);")
                    
                    time.sleep(random.uniform(1, 2))
                    continue
                
                # q chidoteee scroll hasta el boton -bynd
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", follow_button)
                time.sleep(random.uniform(1, 2))
                
                # aaa clickear el boton -bynd
                try:
                    follow_button.click()
                except:
                    # chintrolas fallback con javascript -bynd
                    self.driver.execute_script("arguments[0].click();", follow_button)
                
                self.speedwagon.use_hamon()
                self.stand.add_stand_user(username)
                
                print(f"✅ [{current}/{max_session_follows}] {username}")
                
                # aaa scroll automatico despues de seguir -bynd
                if scroll_container:
                    scroll_amount = random.randint(80, 120)
                    self.driver.execute_script(f"arguments[0].scrollBy(0, {scroll_amount});", scroll_container)
                else:
                    scroll_amount = random.randint(80, 120)
                    self.driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
                
                # chintrolas si no es el ultimo esperar tiempo largo -bynd
                if self.speedwagon.session_follows < max_session_follows:
                    wait = self.speedwagon.get_wait_time()
                    minutes = int(wait // 60)
                    seconds = int(wait % 60)
                    
                    print(f"⏳ Esperando {minutes}m {seconds}s...", end='')
                    
                    # aaa contador regresivo silencioso -bynd
                    for remaining in range(int(wait), 0, -30):
                        time.sleep(30)
                    print(" ✓")
                
            except StaleElementReferenceException:
                time.sleep(2)
                continue
                
            except Exception as e:
                logger.error(f"💥 Error: {e}")
                # ey scroll para salir del error -bynd
                if scroll_container:
                    self.driver.execute_script("arguments[0].scrollBy(0, 150);", scroll_container)
                else:
                    self.driver.execute_script("window.scrollBy(0, 150);")
                time.sleep(random.uniform(3, 5))
        
        print(f"\n🎭 COMPLETADO: {self.speedwagon.session_follows} usuarios seguidos")
        if skipped_count > 0:
            print(f"⏭️ Saltados: {skipped_count}")
        print(f"📊 Total en JSON: {len(self.stand.users_followed)}")
    
    def _display_stand_progress(self, current: int, total: int):
        """q chidoteee muestra progreso con estilo jojo -bynd"""
        print("\n" + "⭐" * current + "✨" * (total - current))
        print(f"🎭 ROUND {current} de {total}")
        print(f"💧 FOLLOWS HOY: {self.speedwagon.current_follows}/{self.speedwagon.daily_limit}")
        print(f"⚡ HAMON: {self.speedwagon.hamon_energy}%")
        
        if current == total:
            print("\n⭐ ¡STAND RUSH FINAL!")
    
    def modo_automatico(self, target: str) -> int:
        """ey modo automatico para n8n con comparador incluido -bynd"""
        print("\n🤖 MODO AUTOMÁTICO N8N")
        print("╔" * 40)
        
        # aaa primero comparar si podemos seguir -bynd
        print("📊 Paso 1: Verificando balance...")
        can_follow = self.comparador()
        
        if not can_follow:
            print("\n❌ Balance insuficiente - Ciclo cancelado")
            print("💡 Espera a tener más seguidores")
            return 1  # chintrolas codigo de salida para n8n -bynd
        
        print("\n✅ Balance OK - Iniciando ciclo...")
        time.sleep(2)
        
        # q chidoteee ejecutar el ciclo de follows -bynd
        print(f"\n🎯 Paso 2: Siguiendo usuarios de {target}")
        self.ora_ora_target(target)
        
        print("\n🤖 MODO AUTOMÁTICO COMPLETADO")
        return 0  # ey exito -bynd
    
    def comparador(self) -> bool:
        """aaa compara seguidores vs seguidos para decidir si seguir mas -bynd"""
        if not self.driver:
            print("❌ Stand no está activo")
            return False
        
        print("\n🔍 COMPARADOR DE BALANCE")
        print("╔" * 40)
        
        try:
            # chintrolas obtener el username del perfil actual -bynd
            print("⏳ Obteniendo datos del perfil...")
            
            # ey ir al perfil -bynd
            self.driver.get("https://www.instagram.com/")
            time.sleep(3)
            
            # q chidoteee buscar el link del perfil en el header -bynd
            try:
                profile_link = self.driver.find_element("xpath", "//a[contains(@href, '/')]//img[@alt]")
                profile_link.click()
                time.sleep(3)
            except:
                print("⚠️  No se pudo ir al perfil automáticamente")
                print("🔍 Por favor ve MANUALMENTE a tu perfil")
                input("Presiona Enter cuando estés en tu perfil...")
            
            # aaa extraer numeros de seguidores y seguidos -bynd
            try:
                # chintrolas buscar los elementos con los contadores -bynd
                stats = self.driver.find_elements("xpath", "//a[contains(@href, '/followers/')]/span/span | //a[contains(@href, '/following/')]/span/span")
                
                if len(stats) < 2:
                    # ey metodo alternativo buscar por estructura -bynd
                    stats = self.driver.find_elements("xpath", "//ul//span[contains(@class, 'html-span')]")
                
                if len(stats) >= 2:
                    # q chidoteee el orden suele ser posts followers following -bynd
                    followers_text = stats[0].text
                    following_text = stats[1].text
                    
                    # aaa limpiar y convertir a numero -bynd
                    # chintrolas manejar K M etc -bynd
                    def parse_number(text):
                        text = text.replace(',', '').replace('.', '').strip()
                        if 'K' in text or 'k' in text:
                            return int(float(text.replace('K', '').replace('k', '')) * 1000)
                        elif 'M' in text or 'm' in text:
                            return int(float(text.replace('M', '').replace('m', '')) * 1000000)
                        else:
                            return int(text)
                    
                    followers = parse_number(followers_text)
                    following = parse_number(following_text)
                    
                    # ey calcular diferencia -bynd
                    diff = followers - following
                    needed = self.speedwagon.session_limit  # chintrolas 12 -bynd
                    
                    print(f"\n📊 ESTADO ACTUAL:")
                    print(f"   👥 Seguidores: {followers}")
                    print(f"   ➡️  Siguiendo:  {following}")
                    print(f"   📈 Diferencia:  {diff:+d}")
                    print(f"\n🎯 ANÁLISIS:")
                    print(f"   Ciclo completo: {needed} follows")
                    print(f"   Necesitas diferencia >= {needed}")
                    
                    # aaa determinar si se puede hacer ciclo -bynd
                    can_follow = diff >= needed
                    
                    if can_follow:
                        print(f"\n✅ VERDE: Puedes activar ciclo")
                        print(f"   Después del ciclo: {diff - needed:+d}")
                    else:
                        print(f"\n❌ ROJO: No activar ciclo aún")
                        print(f"   Te faltan: {needed - diff} seguidores")
                        print(f"   Si activas quedarías: {diff - needed:+d}")
                    
                    print("╔" * 40)
                    return can_follow
                    
                else:
                    print("⚠️  No se pudieron leer las estadísticas")
                    print("🔍 Asegúrate de estar en tu perfil")
                    return False
                    
            except Exception as e:
                print(f"⚠️  Error extrayendo números: {e}")
                print("\n💡 MÉTODO MANUAL:")
                print("   Mira tu perfil y compara:")
                print(f"   ¿Diferencia >= {self.speedwagon.session_limit}? → Activar")
                print(f"   ¿Diferencia < {self.speedwagon.session_limit}? → NO activar")
                return False
                
        except Exception as e:
            logger.error(f"💥 Error en comparador: {e}")
            print(f"⚠️  Error: {e}")
            return False
    
    def suppress_requests(self):
        """aaa cancela requests pendientes de hace 3 dias o mas -bynd"""
        if not self.driver:
            logger.error("🚫 Stand no está activo")
            return
        
        print("\n🔍 SUPPRESS REQUESTS MODE")
        print("🔥" * 40)
        print("Buscando usuarios activos con 3+ días...")
        
        # chintrolas filtrar usuarios activos con 3 dias minimo -bynd
        now = datetime.now()
        users_to_check = []
        
        for username, data in self.stand.users_followed.items():
            # ey solo usuarios activos -bynd
            if data.get('status') != 'active':
                continue
            
            follow_date = datetime.fromisoformat(data['followed_at'])
            days_old = (now - follow_date).days
            
            # q chidoteee solo 3 dias o mas -bynd
            if days_old >= 3:
                users_to_check.append({
                    'username': username,
                    'days': days_old,
                    'data': data
                })
        
        if not users_to_check:
            print("\n⭐ No hay usuarios con 3+ días para revisar")
            return
        
        print(f"📊 Encontrados: {len(users_to_check)} usuarios para revisar")
        print("\n💡 PROCESO:")
        print("1. Iré al perfil de cada usuario")
        print("2. Detectaré botón 'Requested/Solicitado'")
        print("3. Cancelaré la solicitud automáticamente")
        print("4. Actualizaré el JSON")
        print("🔥" * 40)
        
        choice = input("\n¿Continuar con suppress requests? (s/N): ").lower().strip()
        
        if choice != 's':
            print("❌ Operación cancelada")
            return
        
        print("\n🎭 INICIANDO SUPPRESS MODE...\n")
        
        try:
            from selenium.common.exceptions import NoSuchElementException
        except ImportError:
            logger.error("💥 Problema con Selenium")
            return
        
        cancelled_count = 0
        following_count = 0
        error_count = 0
        
        # aaa recorrer cada usuario -bynd
        for i, user_info in enumerate(users_to_check, 1):
            username = user_info['username']
            days = user_info['days']
            
            print(f"\n[{i}/{len(users_to_check)}] 🔍 Revisando: {username} ({days} días)")
            
            try:
                # chintrolas ir al perfil -bynd
                profile_url = f"https://www.instagram.com/{username}/"
                self.driver.get(profile_url)
                
                # ey esperar que cargue -bynd
                time.sleep(random.uniform(3, 5))
                
                # q chidoteee buscar boton Requested -bynd
                requested_found = False
                
                try:
                    # aaa buscar boton Requested o Solicitado -bynd
                    requested_button = self.driver.find_element("xpath",
                        "//button[.//div[text()='Requested' or text()='Solicitado']]")
                    requested_found = True
                    
                    print(f"   🎯 REQUEST DETECTADA!")
                    
                    # chintrolas scroll al boton -bynd
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", 
                        requested_button)
                    time.sleep(random.uniform(1, 2))
                    
                    # ey clickear para cancelar -bynd
                    try:
                        requested_button.click()
                    except:
                        self.driver.execute_script("arguments[0].click();", requested_button)
                    
                    time.sleep(random.uniform(1, 2))
                    
                    # q chidoteee confirmar la cancelacion si aparece dialog -bynd
                    try:
                        # aaa buscar boton Unfollow en el dialog de confirmacion -bynd
                        unfollow_confirm = self.driver.find_element("xpath",
                            "//button[text()='Unfollow' or text()='Dejar de seguir']")
                        unfollow_confirm.click()
                        time.sleep(random.uniform(1, 2))
                    except:
                        # chintrolas a veces no hay confirmacion -bynd
                        pass
                    
                    # ey actualizar JSON -bynd
                    if username in self.stand.users_followed:
                        self.stand.users_followed[username]['status'] = 'request_cancelled'
                        self.stand.users_followed[username]['cancelled_at'] = datetime.now().isoformat()
                        self.stand._save_stand_data()
                    
                    cancelled_count += 1
                    print(f"   ✅ REQUEST CANCELADA")
                    
                except NoSuchElementException:
                    # aaa no hay request pendiente este usuario ya te sigue o es publico -bynd
                    following_count += 1
                    print(f"   ✓ Ya te sigue / Es público")
                
                # chintrolas espera conservadora entre usuarios -bynd
                if i < len(users_to_check):
                    wait_time = random.uniform(8, 15)
                    print(f"   ⏳ Esperando {wait_time:.1f}s...")
                    time.sleep(wait_time)
                
            except Exception as e:
                logger.error(f"💥 Error con {username}: {e}")
                error_count += 1
                print(f"   ⚠️ Error, continuando...")
                time.sleep(random.uniform(3, 5))
                continue
        
        # q chidoteee resumen final -bynd
        print("\n" + "🔥" * 40)
        print("SUPPRESS REQUESTS COMPLETADO")
        print("🔥" * 40)
        print(f"🎯 Revisados: {len(users_to_check)}")
        print(f"❌ Requests canceladas: {cancelled_count}")
        print(f"✅ Ya siguiendo: {following_count}")
        if error_count > 0:
            print(f"⚠️ Errores: {error_count}")
        print(f"\n📊 Activos restantes: {sum(1 for u in self.stand.users_followed.values() if u.get('status') == 'active')}")
    
    def retire_old_users_manual(self):
        """q chidoteee modo manual asistido para unfollow -bynd"""
        old_users = self.stand.check_old_stand_users()
        
        if not old_users:
            print("\n⭐ No hay Stand Users antiguos. Todo está bien.")
            return
        
        print(f"\n⚠️ {len(old_users)} usuarios antiguos encontrados")
        print("🔥" * 40)
        print("MODO UNFOLLOW MANUAL ASISTIDO")
        print("🔥" * 40)
        print("\n📋 INSTRUCCIONES:")
        print("1. Te mostraré cada usuario antiguo")
        print("2. Ve MANUALMENTE a Instagram y busca al usuario")
        print("3. Haz UNFOLLOW manualmente")
        print("4. Vuelve aquí y presiona Enter para confirmar")
        print("5. El JSON se actualizará automáticamente")
        print("\n💡 Esto es MÁS SEGURO que unfollow automático")
        print("🔥" * 40)
        
        choice = input("\n¿Continuar con modo asistido? (s/N): ").lower().strip()
        
        if choice != 's':
            print("❌ Operación cancelada")
            return
        
        print("\n🎭 INICIANDO MODO ASISTIDO...\n")
        
        unfollowed_count = 0
        skipped_count = 0
        
        # aaa recorrer cada usuario antiguo -bynd
        for i, username in enumerate(old_users, 1):
            user_data = self.stand.users_followed.get(username, {})
            follow_date = datetime.fromisoformat(user_data.get('followed_at', datetime.now().isoformat()))
            days_old = (datetime.now() - follow_date).days
            stand_type = user_data.get('stand_type', 'Unknown')
            
            print("\n" + "─" * 50)
            print(f"👤 [{i}/{len(old_users)}] Usuario: {username}")
            print(f"📅 Antigüedad: {days_old} días")
            print(f"⭐ Stand Type: {stand_type}")
            print(f"🔗 Link: https://instagram.com/{username}/")
            print("─" * 50)
            
            # ey opciones para el usuario -bynd
            print("\nOpciones:")
            print("  [Enter] = Ya hice unfollow")
            print("  [s] = Saltar este usuario (mantener)")
            print("  [q] = Salir del modo asistido")
            
            action = input("\nTu acción: ").lower().strip()
            
            if action == 'q':
                print("\n⚠️ Saliendo del modo asistido...")
                break
            elif action == 's':
                skipped_count += 1
                print(f"⏭️ Saltado: {username}")
                continue
            else:
                # chintrolas el usuario confirma que hizo unfollow -bynd
                # aaa actualizar JSON a inactive -bynd
                if username in self.stand.users_followed:
                    self.stand.users_followed[username]['status'] = 'inactive'
                    self.stand.users_followed[username]['unfollowed_at'] = datetime.now().isoformat()
                
                unfollowed_count += 1
                print(f"✅ Confirmado unfollow: {username}")
        
        # q chidoteee guardar cambios en JSON -bynd
        self.stand._save_stand_data()
        
        print("\n" + "🔥" * 40)
        print("MODO ASISTIDO COMPLETADO")
        print("🔥" * 40)
        print(f"✅ Unfollowed confirmados: {unfollowed_count}")
        if skipped_count > 0:
            print(f"⏭️ Saltados: {skipped_count}")
        print(f"📊 Total activos en JSON: {sum(1 for u in self.stand.users_followed.values() if u.get('status') == 'active')}")
        print("\n💡 JSON actualizado exitosamente")
    
    def run(self):
        """chintrolas ejecuta el ciclo principal -bynd"""
        if not self.awaken_stand():
            return
        
        print("\n" + "🎭" * 30)
        print("   JOJO'S INSTAGRAM BOT ACTIVADO")
        print("   HTML PARSING EDITION")
        print("🎭" * 30)
        
        while True:
            print("\n" + "╔" * 40)
            print("MENÚ DEL STAND:")
            print("1. 📊 Ver estadísticas")
            print("2. ⚖️ Comparador (¿Puedo seguir más?)")
            print("3. ⭐ Unfollow Manual Asistido")
            print("4. 🎯 ORA ORA (Seguir seguidores de X)")
            print("5. 🤖 Modo Automático (Comparador + ORA)")
            print("6. 🔍 Suppress Requests (Cancelar pendientes 3+ días)")
            print("7. 📜 Ver todos los Stand Users")
            print("8. 🔄 Reset contador de sesión")
            print("9. 🪪 Guardar sesión (cookies)")
            print("0. 🏃 Nigerundayo (Salir)")
            print("╔" * 40)
            
            choice = input("\nElige tu Stand Power [0-9]: ").strip()
            
            if choice == "1":
                self._inspect_stand_stats()
            elif choice == "2":
                can_follow = self.comparador()
                if can_follow:
                    print("\n💡 TIP: Puedes usar opción 4 o 5 para seguir más usuarios")
            elif choice == "3":
                self.retire_old_users_manual()
            elif choice == "4":
                target = input("\n🎭 Nombre del objetivo (cuenta pública): ").strip()
                if target:
                    self.ora_ora_target(target)
                else:
                    print("❌ ¡Necesito un objetivo Stand!")
            elif choice == "5":
                target = input("\n🎭 Nombre del objetivo (cuenta pública): ").strip()
                if target:
                    self.modo_automatico(target)
                else:
                    print("❌ ¡Necesito un objetivo Stand!")
            elif choice == "6":
                self.suppress_requests()
            elif choice == "7":
                self._show_all_users()
            elif choice == "8":
                self.speedwagon.reset_session()
                print("\n✅ Contador de sesión reseteado")
            elif choice == "9":
                if self.driver:
                    self._save_cookies()
                    print("\n✅ Sesión guardada exitosamente")
                else:
                    print("\n❌ No hay sesión activa para guardar")
            elif choice == "0":
                print("\n" + "⭐" * 20)
                print("¡YARE YARE DAZE!")
                print("¡Hasta la próxima aventura!")
                print("⭐" * 20)
                if self.driver:
                    # chintrolas guardar cookies antes de salir -bynd
                    self._save_cookies()
                    self.driver.quit()
                break
            else:
                print("❌ Opción no válida. El Stand está confundido.")
    
    def _inspect_stand_stats(self):
        """ey muestra estadisticas del stand -bynd"""
        total = len(self.stand.users_followed)
        if total == 0:
            print("\n📊 No hay Stand Users todavía. ¡Es hora de empezar!")
            return
        
        # aaa separar por status -bynd
        active_users = {k: v for k, v in self.stand.users_followed.items() if v.get('status') == 'active'}
        inactive_users = {k: v for k, v in self.stand.users_followed.items() if v.get('status') == 'inactive'}
        cancelled_users = {k: v for k, v in self.stand.users_followed.items() if v.get('status') == 'request_cancelled'}
        
        # aaa calcular antiguedad solo de activos -bynd
        now = datetime.now()
        ages = []
        for data in active_users.values():
            follow_date = datetime.fromisoformat(data['followed_at'])
            age = now - follow_date
            ages.append(age.days)
        
        print(f"\n📊 ESTADÍSTICAS DEL STAND:")
        print(f"   Total Stand Users: {total}")
        print(f"   ⭐ Activos: {len(active_users)}")
        print(f"   💤 Inactivos: {len(inactive_users)}")
        print(f"   ❌ Requests Canceladas: {len(cancelled_users)}")
        
        if ages:
            print(f"   Usuario más antiguo: {max(ages)} días")
            print(f"   Usuario más reciente: {min(ages)} días")
        
        # chintrolas contar por tipo de stand solo activos -bynd
        stand_counts = {}
        for data in active_users.values():
            stand_type = data['stand_type']
            stand_counts[stand_type] = stand_counts.get(stand_type, 0) + 1
        
        if stand_counts:
            print(f"\n⭐ TIPOS DE STAND (activos):")
            for stand_type, count in stand_counts.items():
                percentage = (count / len(active_users)) * 100
                print(f"   {stand_type}: {count} ({percentage:.1f}%)")
        
        # q chidoteee mostrar ultimos usuarios activos -bynd
        if active_users:
            print(f"\n✨ ÚLTIMOS STAND USERS ACTIVOS:")
            recent = list(active_users.items())[-3:]
            for username, data in recent:
                days = (now - datetime.fromisoformat(data['followed_at'])).days
                print(f"   • {username} ({days} días, {data['stand_type']})")
        
        # ey mostrar algunos inactivos si hay -bynd
        if inactive_users:
            print(f"\n💤 ALGUNOS INACTIVOS:")
            recent_inactive = list(inactive_users.items())[-3:]
            for username, data in recent_inactive:
                unfollowed_date = data.get('unfollowed_at', 'unknown')
                if unfollowed_date != 'unknown':
                    days_since = (now - datetime.fromisoformat(unfollowed_date)).days
                    print(f"   • {username} (unfollowed hace {days_since} días)")
                else:
                    print(f"   • {username}")
        
        # chintrolas mostrar requests canceladas recientes -bynd
        if cancelled_users:
            print(f"\n❌ REQUESTS CANCELADAS RECIENTES:")
            recent_cancelled = list(cancelled_users.items())[-3:]
            for username, data in recent_cancelled:
                cancelled_date = data.get('cancelled_at', 'unknown')
                if cancelled_date != 'unknown':
                    days_since = (now - datetime.fromisoformat(cancelled_date)).days
                    print(f"   • {username} (cancelada hace {days_since} días)")
                else:
                    print(f"   • {username}")
    
    def _show_all_users(self):
        """aaa muestra todos los usuarios -bynd"""
        if not self.stand.users_followed:
            print("\n📜 No hay Stand Users registrados")
            return
        
        print("\n" + "⭐" * 20)
        print("     TODOS LOS STAND USERS")
        print("⭐" * 20)
        
        sorted_users = sorted(
            self.stand.users_followed.items(),
            key=lambda x: datetime.fromisoformat(x[1]['followed_at']),
            reverse=True
        )
        
        for i, (username, data) in enumerate(sorted_users, 1):
            days = (datetime.now() - datetime.fromisoformat(data['followed_at'])).days
            stand_icon = "⭐" if data['stand_type'] in ['Star Platinum', 'The World'] else "✨"
            
            # ey mostrar status con emoji -bynd
            status = data.get('status', 'active')
            if status == 'active':
                status_emoji = "🟢"
            elif status == 'request_cancelled':
                status_emoji = "❌"
            else:
                status_emoji = "💤"
            
            print(f"{i:3d}. {stand_icon} {username:22} | {days:3d} días | {data['stand_type']:15} | {status_emoji} {status}")
        
        # chintrolas contar por status -bynd
        active_count = sum(1 for data in self.stand.users_followed.values() if data.get('status') == 'active')
        inactive_count = sum(1 for data in self.stand.users_followed.values() if data.get('status') == 'inactive')
        cancelled_count = sum(1 for data in self.stand.users_followed.values() if data.get('status') == 'request_cancelled')
        
        print(f"\n🎭 Total: {len(self.stand.users_followed)} Stand Users")
        print(f"   🟢 Activos: {active_count}")
        print(f"   💤 Inactivos: {inactive_count}")
        print(f"   ❌ Requests Canceladas: {cancelled_count}")


def main():
    """ey funcion principal punto de entrada -bynd"""
    import argparse
    
    # aaa parser para modo automatico n8n -bynd
    parser = argparse.ArgumentParser(description='JOJO Instagram Bot')
    parser.add_argument('--auto', type=str, help='Modo automático con target (para n8n)')
    parser.add_argument('--comparador', action='store_true', help='Solo ejecutar comparador')
    args = parser.parse_args()
    
    # chintrolas modo comparador solo -bynd
    if args.comparador:
        print("\n🤖 MODO COMPARADOR AUTOMÁTICO")
        bot = JojoBot()
        if not bot.awaken_stand():
            sys.exit(1)
        result = bot.comparador()
        sys.exit(0 if result else 1)
    
    # q chidoteee modo automatico para n8n -bynd
    if args.auto:
        print("\n🤖 MODO AUTOMÁTICO N8N ACTIVADO")
        print(f"🎯 Target: {args.auto}")
        bot = JojoBot()
        if not bot.awaken_stand():
            sys.exit(1)
        exit_code = bot.modo_automatico(args.auto)
        sys.exit(exit_code)
    
    # ey modo normal interactivo -bynd
    print("\n" + "⭐" * 60)
    print("JOJO'S BIZARRE INSTAGRAM ADVENTURE".center(60))
    print("HTML Parsing Edition".center(60))
    print("⭐" * 60)
    
    print("\n" + "⚠️ " * 20)
    print("ADVERTENCIA DE SPEEDWAGON:")
    print("1. Este Stand es para PRUEBAS")
    print("2. Instagram puede BANEARTE")
    print("3. Usa una cuenta de PRUEBA")
    print("4. Tempo conservador (~8 minutos)")
    print("5. Límite: 12 usuarios por día")
    print("6. El AUTOR no es responsable")
    print("⚠️ " * 20)
    
    confirm = input("\n¿Despertar tu Stand? (s/N): ").lower().strip()
    
    if confirm != 's':
        print("\n🎭 No todos están destinados a ser Stand Users...")
        return
    
    bot = JojoBot()
    bot.run()


if __name__ == "__main__":
    # ey verificar dependencias -bynd
    print("🔍 Verificando Stand Powers...")
    
    try:
        import selenium
        print("✅ Selenium instalado")
    except ImportError:
        print("❌ Selenium no instalado")
        print("   Ejecuta: pip install selenium")
        sys.exit(1)
    
    print("\n⭐ Todos los Stand Powers verificados. ¡YARE YARE DAZE!")
    
    # chintrolas mostrar ayuda de modos automaticos -bynd
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help']:
        print("\n📖 USO DEL BOT:")
        print("\n🎮 Modo Interactivo (Normal):")
        print("   python jojo_insta_bot.py")
        print("\n🤖 Modo Automático N8N:")
        print("   python jojo_insta_bot.py --auto <target>")
        print("   Ejemplo: python jojo_insta_bot.py --auto elonmusk")
        print("   → Ejecuta comparador + follows si balance OK")
        print("   → Exit code 0 = éxito, 1 = no ejecutó")
        print("\n⚖️ Solo Comparador:")
        print("   python jojo_insta_bot.py --comparador")
        print("   → Exit code 0 = puede seguir, 1 = no puede")
        print("\n💡 Para N8N usa Execute Command con --auto")
        sys.exit(0)
    
    main()
