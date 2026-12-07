from flask import Flask, request
import ssl
import glob
from werkzeug.serving import ThreadedWSGIServer

app = Flask(__name__)

# Criação da aplicação web
@app.route("/")
def inicio():
    return "<h1>Hello World!</h1>"

# Criação de um contexto de configuração TLS
# (guarda as configurações de segurança utilizadas pelo servidor)
context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)

# Informa qual é o certificado do servidor (server.crt)
# e qual é a chave privada correspondente (server.key)
for arquivo_certificado in glob.glob("certificados/server/*.crt"):
    arquivo_chave = arquivo_certificado.replace(".crt", ".key")
    context.load_cert_chain(arquivo_certificado, arquivo_chave)
    print(f"Certificado carregado: {arquivo_certificado}")
    print(f"Chave carregada: {arquivo_chave}")

# Informa quais CAs são confiáveis para validar os certificados dos clientes
for arquivo_ca in glob.glob("certificados/ca/*.crt*"):
    context.load_verify_locations(arquivo_ca)
    print(f"CA carregada: {arquivo_ca}")

# Exige que o cliente apresente um certificado válido
# Certificados ausentes ou não confiáveis serão rejeitados
context.verify_mode = ssl.CERT_REQUIRED

# Define que a comunicação deve utilizar TLS 1.3
context.minimum_version = ssl.TLSVersion.TLSv1_3
context.maximum_version = ssl.TLSVersion.TLSv1_3


# Exibe a versão da biblioteca OpenSSL utilizada pelo Python
print("\n===== INICIALIZAÇÃO DO SERVIDOR =====")
print("Biblioteca TLS:", ssl.OPENSSL_VERSION)

# Exibe os algoritmos (cifras) suportados pelo servidor no TLS 1.3
print("\nAlgoritmos suportados pelo servidor:")
for cifra in context.get_ciphers():
    if cifra["protocol"] == "TLSv1.3":
        print("-", cifra["name"])

# Extrai o Common Name (CN) de um certificado
def obter_cn(informacao):
    for grupo in informacao:
        for atributo, valor in grupo:
            if atributo == "commonName":
                return valor

    return "CN não encontrado"

# Executa antes de cada requisição recebida pelo servidor
@app.before_request
def registrar_conexao():
    # Obtém o socket da conexão atual
    sock = request.environ.get("werkzeug.socket")

    # Obtém o certificado apresentado pelo cliente
    certificado = sock.getpeercert()

    # Extrai o CN do cliente e da CA emissora
    cn_cliente = obter_cn(certificado["subject"])
    cn_ca = obter_cn(certificado["issuer"])

    # Obtém informações sobre a conexão TLS estabelecida
    versao = sock.version()
    cifra = sock.cipher()

    # Exibe as informações da conexão no terminal
    print("\n===== CLIENTE CONECTADO =====")
    print("CN do cliente:", cn_cliente)
    print("CA emissora:", cn_ca)
    print("Versão TLS:", versao)
    print("Algoritmo utilizado:", cifra[0])


# Servidor personalizado para capturar erros durante o handshake TLS
# ThreadedWSGIServer garante que o servidor seja multiusuário (atende a mais de uma requisição simultânea)
class ServidorTLS(ThreadedWSGIServer):
    def get_request(self):
        try:
            return super().get_request()
        except ssl.SSLCertVerificationError as erro:
            print("\n===== ERRO DE AUTENTICAÇÃO =====")
            print("Certificado do cliente inválido ou não confiável.")
            print("Detalhe:", erro)
            print("Conexão rejeitada.")
            raise

servidor = ServidorTLS(
    "0.0.0.0",      # permite que o servidor receba conexões por suas interfaces de rede, não apenas pelo localhost
    4433,           # define a porta em que o servidor ficará disponível
    app,
    ssl_context=context # usa todas as configurações TLS definidas
)

# Inicia o servidor
print("\nServidor aguardando conexões...")
print("Acesse: https://localhost:4433")
print("Ou utilize o IP da máquina na rede: https://<IP-DA-MAQUINA>:4433")
servidor.serve_forever()