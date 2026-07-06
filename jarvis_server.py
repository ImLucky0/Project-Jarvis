import psutil
from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess
import sys
import platform
import threading
import re
import time
import requests
import pyautogui
import urllib.parse
from datetime import datetime


app = Flask(__name__)
CORS(app)

IS_WINDOWS = platform.system() == "Windows"


CONTATOS = {
    "pai":            "554499750741",
    "mãe":            "554498353210",
    "felipe":         "554491292322",
    "eu":             "5544991768616",
    "grupo dos noia": "https://chat.whatsapp.com/HGy9cnGYmW58hcPS9CU8VS",
    "caga grosso":    "https://chat.whatsapp.com/E1yBi5hMFckGZ0S2eBIGXT",
}


# Abrir Pastas
PASTAS = {
    "downloads":     r"C:\Users\Administrator\Downloads",
    "documentos":    r"C:\Users\Administrator\Documents",
    "Minhas Coisas": r"C:\Users\Administrator\Desktop\Minhas Coisas",
}

APPS = {
    "discord": "start discord:",
    "spotify": "start spotify:",
    "steam":   "start steam:",
    "chrome":  "start chrome",
    "vscode":  "start code"
}


# Lembrete/Alarmes
lembretes_ativos = []

# Cronômetro
cronometro_inicio = None
cronometro_ativo  = False

# Modo não perturbe
nao_perturbe_ativo = False
nao_perturbe_fim   = None

def disparar_lembrete(mensagem: str, segundos: int):
    time.sleep(segundos)
    print(f"[JARVIS] Lembrete disparado: {mensagem}")
    if IS_WINDOWS:
        subprocess.Popen(
            f'powershell -Command "Add-Type -AssemblyName System.Windows.Forms; '
            f'[System.Windows.Forms.MessageBox]::Show(\'{mensagem}\', \'JARVIS — Lembrete\')"',
            shell=True
        )

def abrir(comando_win: str, comando_linux: str = None):
    try:
        if IS_WINDOWS:
            subprocess.Popen(comando_win, shell=True)
        elif comando_linux:
            subprocess.Popen(comando_linux, shell=True)
    except Exception as e:
        print(f"[JARVIS] Erro ao abrir aplicativo: {e}")

def saudacao_por_hora():
    hora = datetime.now().hour
    if 5 <= hora < 12:
        return "bom dia"
    elif 12 <= hora < 18:
        return "boa tarde"
    else:
        return "boa noite"



@app.route('/comando', methods=['POST'])
def executar_comando():
    dados = request.json or {}
    comando = dados.get("comando", "").lower().strip()

    global cronometro_inicio, cronometro_ativo, nao_perturbe_ativo, nao_perturbe_fim

    print(f"[JARVIS] Comando recebido: '{comando}'")

    # Modo não perturbe
    if nao_perturbe_ativo:
        if datetime.now() >= nao_perturbe_fim:
            nao_perturbe_ativo = False
        elif any(p in comando for p in ["jarvis acorda", "acorda jarvis", "sair do modo silencioso", "desativar modo silencioso"]):
            nao_perturbe_ativo = False
            return jsonify({"resposta": "Modo silencioso desativado. Estou de volta, Senhor."})
        else:
            return jsonify({"resposta": ""})

    resposta = "Comando não reconhecido, Senhor. Diga 'help' para ver os comandos disponíveis."

    # Mensagens de saudação.
    if any(p in comando for p in ["olá", "ola", "oi", "e aí", "e ai", "hey"]):
        periodo = saudacao_por_hora()
        respostas_saudacao = {
            "bom dia":   "Bom dia, Senhor! Como posso ajudá-lo?",
            "boa tarde": "Boa tarde, Senhor! O que deseja?",
            "boa noite": "Boa noite, Senhor! Às suas ordens.",
        }
        resposta = respostas_saudacao[periodo]

    elif "bom dia" in comando:
        resposta = "Bom dia, Senhor! Às suas ordens."

    elif "boa tarde" in comando:
        resposta = "Boa tarde, Senhor! O que deseja?"

    elif "boa noite" in comando:
        resposta = "Boa noite, Senhor! Às suas ordens."

    elif any(p in comando for p in ["tudo bem", "como vai", "como você está", "tudo bom"]):
        resposta = "Tudo certo, todos os sistemas funcionando perfeitamente, Senhor."

    elif any(p in comando for p in ["ok", "obrigado", "valeu", "muito obrigado"]):
        resposta = "Beleza, Senhor. Às suas ordens."


    # Comando de ajuda/help.
    elif any(p in comando for p in ["help", "comandos", "o que sabe fazer", "o que você pode fazer"]):
        resposta = (
            "Eu posso realizar várias tarefas, Senhor. "
            "Dizer as horas e a data. "
            "Pesquisar no Google por voz. "
            "Abrir pastas como Downloads e outros diretórios. "
            "Controlar volume do sistema. "
            "Criar lembretes por tempo. "
            "Desligar ou reiniciar o computador. "
            "Tirar print da tela. "
            "Abrir sites e aplicativos. "
            "Abrir conversas no WhatsApp. "
            "Protocolo Turbo e Protocolo Delta."
        )


    # Datas e horas.
    elif any(p in comando for p in ["que horas são", "que horas sao", "horas", "hora"]):
        agora = datetime.now()
        hora  = agora.strftime("%H")
        minu  = agora.strftime("%M")
        resposta = f"Agora são {hora} horas e {minu} minutos, Senhor."

    elif any(p in comando for p in ["que dia é", "que dia e", "qual a data", "data de hoje", "data"]):
        meses = [
            "janeiro", "fevereiro", "março", "abril", "maio", "junho",
            "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"
        ]
        agora = datetime.now()
        dia   = agora.day
        mes   = meses[agora.month - 1]
        ano   = agora.year
        resposta = f"Hoje é dia {dia} de {mes} de {ano}, Senhor."


    # Pesquisa no Google.
    elif any(p in comando for p in ["pesquisar", "pesquisa", "buscar", "busca", "procurar"]):
        for palavra in ["pesquisar sobre", "pesquisar", "buscar por", "buscar", "procurar", "busca"]:
            if palavra in comando:
                termo = comando.split(palavra, 1)[-1].strip()
                break
        else:
            termo = comando
        if termo:
            url = f"https://www.google.com/search?q={termo.replace(' ', '+')}"
            abrir(f'start brave "{url}"', f'brave-browser "{url}"')
            resposta = f"Pesquisando por {termo} no Google, Senhor."
        else:
            resposta = "O que deseja pesquisar, Senhor?"


    # Informações do PC.
    elif any(p in comando for p in ["status do sistema", "status do computador", "diagnóstico"]):
        cpu   = psutil.cpu_percent(interval=1)
        ram   = psutil.virtual_memory()
        disco = psutil.disk_usage("C:")
        resposta = (
            f"CPU em {cpu}% . "
            f"RAM em {ram.percent}% . "
            f"Disco em {disco.percent}% ."
        )


    # Abrir pastas.
    elif any(p in comando for p in ["abrir downloads", "pasta downloads", "downloads"]):
        abrir(f'start explorer "{PASTAS["downloads"]}"')
        resposta = "Abrindo a pasta Downloads, Senhor."

    elif any(p in comando for p in ["abrir documentos", "pasta documentos", "documentos"]):
        abrir(f'start explorer "{PASTAS["documentos"]}"')
        resposta = "Abrindo a pasta Documentos, Senhor."

    elif any(p in comando for p in ["abrir pasta pessoal", "pasta pessoal", "minhas coisas"]):
        abrir(f'start explorer "{PASTAS["Minhas Coisas"]}"')
        resposta = "Abrindo a pasta pessoal, Senhor."


    # Volume.
    elif any(p in comando for p in ["aumentar volume", "volume mais", "mais volume"]):
        for _ in range(5):
            pyautogui.press("volumeup")
        resposta = "Volume aumentado, Senhor."

    elif any(p in comando for p in ["diminuir volume", "volume menos", "menos volume", "baixar volume"]):
        for _ in range(5):
            pyautogui.press("volumedown")
        resposta = "Volume diminuído, Senhor."

    elif any(p in comando for p in ["mutar", "mudo", "silenciar", "sem som"]):
        pyautogui.press("volumemute")
        resposta = "Áudio silenciado, Senhor."

    elif any(p in comando for p in ["desmutar", "tirar mudo", "ligar som", "ativar som"]):
        pyautogui.press("volumemute")
        resposta = "Áudio reativado, Senhor."


    # WhatsApp — abrir conversa ou grupo.
    elif any(p in comando for p in ["abrir conversa", "whatsapp para", "chamar", "mandar mensagem para", "enviar mensagem para"]):
        contato = ""
        for palavra in ["abrir conversa com", "whatsapp para", "chamar", "mandar mensagem para", "enviar mensagem para"]:
            if palavra in comando:
                contato = comando.split(palavra, 1)[-1].strip()
                break

        numero = CONTATOS.get(contato, "")

        saudacoes_msg = {
            "bom dia":   "Bom dia",
            "boa tarde": "Boa tarde",
            "boa noite": "Boa noite",
        }
        mensagem_padrao = saudacoes_msg[saudacao_por_hora()]

        if contato and numero:
            if numero.startswith("https://"):
                abrir(f'start brave "{numero}"', f'brave-browser "{numero}"')
            else:
                msg_encoded = urllib.parse.quote(mensagem_padrao)
                url = f"https://wa.me/{numero}?text={msg_encoded}"
                abrir(f'start brave "{url}"', f'brave-browser "{url}"')
            resposta = f"Abrindo conversa com {contato} no WhatsApp, Senhor."
        elif contato:
            abrir('start https://web.whatsapp.com/', 'xdg-open https://web.whatsapp.com/')
            resposta = f"Contato '{contato}' não encontrado, Senhor. Abrindo o WhatsApp."
        else:
            abrir('start https://web.whatsapp.com/', 'xdg-open https://web.whatsapp.com/')
            resposta = "Abrindo o WhatsApp Web, Senhor."


    # Cronômetro.
    elif any(p in comando for p in ["iniciar cronômetro", "iniciar cronometro", "começar cronômetro", "comecar cronometro", "start cronômetro"]):
        cronometro_inicio = datetime.now()
        cronometro_ativo  = True
        resposta = "Cronômetro iniciado, Senhor."

    elif any(p in comando for p in ["parar cronômetro", "parar cronometro", "stop cronômetro", "quanto tempo", "tempo do cronômetro", "tempo do cronometro"]):
        if cronometro_ativo and cronometro_inicio:
            delta    = datetime.now() - cronometro_inicio
            total    = int(delta.total_seconds())
            horas    = total // 3600
            minutos  = (total % 3600) // 60
            segundos = total % 60
            cronometro_ativo  = False
            cronometro_inicio = None
            if horas > 0:
                resposta = f"Cronômetro parado. Tempo decorrido: {horas} horas, {minutos} minutos e {segundos} segundos, Senhor."
            elif minutos > 0:
                resposta = f"Cronômetro parado. Tempo decorrido: {minutos} minutos e {segundos} segundos, Senhor."
            else:
                resposta = f"Cronômetro parado. Tempo decorrido: {segundos} segundos, Senhor."
        else:
            resposta = "Nenhum cronômetro está ativo, Senhor."

    elif any(p in comando for p in ["resetar cronômetro", "resetar cronometro", "reiniciar cronômetro", "reiniciar cronometro"]):
        cronometro_inicio = datetime.now() if cronometro_ativo else None
        resposta = "Cronômetro resetado, Senhor." if cronometro_ativo else "Nenhum cronômetro ativo para resetar, Senhor."


    # Modo não perturbe.
    elif any(p in comando for p in ["jarvis dorme", "modo silencioso", "não me perturbe", "dorme jarvis", "ativar modo silencioso"]):
        minutos_match = re.search(r'(\d+)\s*minuto', comando)
        horas_match   = re.search(r'(\d+)\s*hora', comando)

        if horas_match:
            duracao_seg = int(horas_match.group(1)) * 3600
            unidade     = f"{horas_match.group(1)} horas"
        elif minutos_match:
            duracao_seg = int(minutos_match.group(1)) * 60
            unidade     = f"{minutos_match.group(1)} minutos"
        else:
            duracao_seg = 30 * 60
            unidade     = "30 minutos"

        nao_perturbe_ativo = True
        from datetime import timedelta
        nao_perturbe_fim   = datetime.now() + timedelta(seconds=duracao_seg)
        resposta = f"Modo silencioso ativado por {unidade}."


    # Lembrete e alarme.
    elif any(p in comando for p in ["lembrete", "lembra", "alarme", "me avisa"]):
        minutos        = re.search(r'(\d+)\s*minuto', comando)
        segundos_match = re.search(r'(\d+)\s*segundo', comando)

        if minutos:
            secs    = int(minutos.group(1)) * 60
            unidade = f"{minutos.group(1)} minutos"
        elif segundos_match:
            secs    = int(segundos_match.group(1))
            unidade = f"{segundos_match.group(1)} segundos"
        else:
            secs = None

        if secs:
            msg_lembrete = "Senhor, o tempo do lembrete chegou!"
            threading.Thread(target=disparar_lembrete, args=(msg_lembrete, secs), daemon=True).start()
            resposta = f"Certo, Senhor. Te aviso em {unidade}."
        else:
            resposta = "Não entendi o tempo do lembrete. Repita por favor."


    # Print da tela.
    elif any(p in comando for p in ["print", "screenshot", "captura de tela", "printscreen", "tirar print"]):
        caminho = rf"C:\Users\Administrator\Downloads\print_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        pyautogui.screenshot(caminho)
        resposta = "Print salvo na pasta Downloads, Senhor."


    # Navegação.
    elif "youtube" in comando:
        abrir("start https://youtube.com", "xdg-open https://youtube.com")
        resposta = "Abrindo o YouTube, Senhor."

    elif any(p in comando for p in ["abrir whatsapp", "whatsapp web", "whatsapp"]):
        abrir("start https://web.whatsapp.com/", "xdg-open https://web.whatsapp.com/")
        resposta = "Abrindo o WhatsApp Web, Senhor."

    elif any(p in comando for p in ["abrir navegador", "google", "navegador"]):
        abrir("start https://google.com", "xdg-open https://google.com")
        resposta = "Abrindo o navegador, Senhor."


    # Apps do sistema.
    elif any(p in comando for p in ["abrir vs code", "visual studio", "vscode", "código", "codigo"]):
        abrir("start code", "code")
        resposta = "Inicializando o Visual Studio Code, Senhor."

    elif any(p in comando for p in ["arquivos", "explorador", "explorer"]):
        abrir("start explorer", "nautilus")
        resposta = "Abrindo o explorador de arquivos, Senhor."

    elif "hydra" in comando:
        abrir("start hydralauncher:", "hydra")
        resposta = "Abrindo o Hydra Launcher, Senhor."

    elif "discord" in comando:
        abrir("start discord:", "discord")
        resposta = "Iniciando o Discord, Senhor."

    elif any(p in comando for p in ["calculadora", "calcular", "conta"]):
        abrir("start calc", "gnome-calculator")
        resposta = "Calculadora aberta, Senhor."

    elif any(p in comando for p in ["ligar aura", "aura", "ligar spotify", "jarvis ligar aura"]):
        abrir(
            "start spotify:track:2zYzyRzz6pRmhPzyfMEC8s",
            "spotify --uri=spotify:track:2zYzyRzz6pRmhPzyfMEC8s"
        )
        resposta = "Ligando Aura."


    # Controlador de música no Spotify.
    elif any(p in comando for p in ["pausar", "pause", "pausar música", "pausar musica"]):
        pyautogui.press("playpause")
        resposta = "Música pausada, Senhor."

    elif any(p in comando for p in ["despausar", "continuar música", "continuar musica", "play", "retomar"]):
        pyautogui.press("playpause")
        resposta = "Retomando a música, Senhor."

    elif any(p in comando for p in ["next", "próxima", "proxima"]):
        pyautogui.press("nexttrack")
        resposta = "Pulando a música, Senhor."

    elif any(p in comando for p in ["volte", "voltar", "anterior"]):
        pyautogui.press("prevtrack")
        resposta = "Voltando a música, Senhor."


    # Protocolo P.
    elif any(p in comando for p in ["protocolo p", "bota um porno aí jarvis", "coloca um porno aí jarvis", "iniciar protocolo p"]):
        abrir(
            'start brave --incognito "https://pt.pornhub.com/view_video.php?viewkey=68d173fb97f2c" "https://pt.pornhub.com/view_video.php?viewkey=68a88d627de77" "https://www.eporner.com/video-IQ3awDSQodG/purple-bitch-fucks-her-stepbrother-pov-domination/" "https://cnnamador.com/mariana-ladeira-batendo-punheta-e-mamando-a-piroca-do-moreno/?play=true" "https://xvideosputaria.com/ninfeta-mari-ladeira-fazendo-garganta-profunda-no-boquete-i/" "https://xvideosputaria.com/mari-avila-boqueteira-profissional-mamando-e-tirando-leite-do-pau-f/" "https://www.xvideosbuceta.com/mari-avila-pagando-boquete-no-macho-sortudo-safado-q/"',
            'brave-browser --incognito "https://pt.pornhub.com/view_video.php?viewkey=68d173fb97f2c" "https://pt.pornhub.com/view_video.php?viewkey=68a88d627de77" "https://www.eporner.com/video-IQ3awDSQodG/purple-bitch-fucks-her-stepbrother-pov-domination/" "https://cnnamador.com/mariana-ladeira-batendo-punheta-e-mamando-a-piroca-do-moreno/?play=true" "https://xvideosputaria.com/ninfeta-mari-ladeira-fazendo-garganta-profunda-no-boquete-i/" "https://xvideosputaria.com/mari-avila-boqueteira-profissional-mamando-e-tirando-leite-do-pau-f/" "https://www.xvideosbuceta.com/mari-avila-pagando-boquete-no-macho-sortudo-safado-q/"'
        )
        resposta = "Abrindo kkk Senhor."


    # Protocolo Turbo.
    elif any(p in comando for p in ["protocolo turbo", "protocolo t", "iniciar protocolo t"]):
        def protocolo_turbo():
            abrir(
                'start brave --new-window "https://encontrei.info/" "https://claude.ai" "https://youtube.com" "https://web.whatsapp.com/"',
                'brave-browser --new-window "https://encontrei.info/" "https://claude.ai" "https://youtube.com" "https://web.whatsapp.com/"'
            )
            time.sleep(2)
            abrir("start spotify:", "spotify")
            time.sleep(1)
            abrir("start explorer", "nautilus")
        threading.Thread(target=protocolo_turbo, daemon=True).start()
        resposta = "Protocolo Turbo iniciado."


    # Desligar / Reiniciar PC.
    elif any(p in comando for p in ["desligar computador", "desligar pc", "desligar o pc"]):
        resposta = "Desligando o computador em 10 segundos, Senhor."
        def desligar():
            time.sleep(2)
            subprocess.Popen("shutdown /s /t 10", shell=True)
        threading.Thread(target=desligar, daemon=True).start()

    elif any(p in comando for p in ["reiniciar computador", "reiniciar pc", "reiniciar o pc"]):
        resposta = "Reiniciando o computador em 10 segundos, Senhor."
        def reiniciar():
            time.sleep(2)
            subprocess.Popen("shutdown /r /t 10", shell=True)
        threading.Thread(target=reiniciar, daemon=True).start()

    elif any(p in comando for p in ["cancelar desligamento", "cancelar reinicio", "cancelar shutdown"]):
        subprocess.Popen("shutdown /a", shell=True)
        resposta = "Desligamento cancelado, Senhor."


    # Protocolo Delta.
    elif any(p in comando for p in ["protocolo delta", "ativar protocolo delta", "iniciar manobras delta"]):
        def protocolo_delta():
            time.sleep(1)
            if IS_WINDOWS:
                subprocess.Popen("taskkill /F /IM chrome.exe /T", shell=True)
                subprocess.Popen("taskkill /F /IM brave.exe /T", shell=True)
                subprocess.Popen("taskkill /F /IM spotify.exe /T", shell=True)
                subprocess.Popen("taskkill /F /IM discord.exe /T", shell=True)
                subprocess.Popen("taskkill /F /IM code.exe /T", shell=True)
                subprocess.Popen("taskkill /F /IM msedge.exe /T", shell=True)
            else:
                subprocess.Popen("pkill -f chrome", shell=True)
                subprocess.Popen("pkill -f spotify", shell=True)
                subprocess.Popen("pkill -f firefox", shell=True)
                subprocess.Popen("pkill -f brave", shell=True)
            time.sleep(1)
            sys.exit(0)
        threading.Thread(target=protocolo_delta, daemon=True).start()
        resposta = "Protocolo Delta iniciado. Encerrando."

    elif any(p in comando for p in ["desligar jarvis", "encerrar jarvis", "fechar jarvis", "até logo jarvis"]):
        resposta = "Encerrando todos os sistemas. Foi um prazer ajudar."
        def shutdown():
            time.sleep(1)
            sys.exit(0)
        threading.Thread(target=shutdown, daemon=True).start()

    return jsonify({"resposta": resposta})


if __name__ == '__main__':
    print("=" * 40)
    print("  JARVIS ONLINE")
    print(f"  Sistema: {platform.system()}")
    print(f"  Horário: {datetime.now().strftime('%H:%M')}")
    print("  Porta: 5000")
    print("=" * 40)
    app.run(port=5000, debug=False, use_reloader=False)