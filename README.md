# TLS — Comunicação Segura com TLS 1.3

## Descrição do Serviço

Aplicação web cliente-servidor desenvolvida em Python que implementa comunicação segura utilizando o protocolo **TLS 1.3** com autenticação mútua: tanto o servidor quanto o cliente devem apresentar certificados digitais válidos e assinados por uma Autoridade Certificadora (CA) confiável para estabelecer a conexão.

O servidor é multiusuário (suporta múltiplas requisições simultâneas por meio de *threads*), acessível via endereço IP na rede local e exibe no terminal logs detalhados na inicialização (versão da biblioteca OpenSSL e cifras suportadas) e a cada tentativa de conexão (CN do cliente, CA emissora, versão TLS, cifra negociada ou mensagem de erro caso o certificado seja inválido/não confiável).

## Integrantes

- Letícia Ramos Fernandes
- Otávio Inácio de Oliveira

---

## 1. Tecnologias e Bibliotecas Utilizadas

- **Linguagem:** Python 3.12
- **OpenSSL:** Utilizado para geração da CA, chaves privadas, certificados e keystores.
- **Bibliotecas Python:**
  - **Flask** (framework web): [https://pypi.org/project/Flask/](https://pypi.org/project/Flask/)
  - **Werkzeug** (biblioteca WSGI utilizada pelo Flask, responsável pelo servidor de desenvolvimento e pelo atendimento de requisições HTTP): [https://pypi.org/project/Werkzeug/](https://pypi.org/project/Werkzeug/)

Para verificar a versão do Python instalada:

```bash
python3 --version
```

---

## 2. Como Executar o Servidor

### 2.1. Criar e ativar o ambiente virtual

Na pasta raiz do projeto (`TLS/`), crie o ambiente virtual (caso ainda não exista):

```bash
python3 -m venv venv
```

Ative o ambiente virtual (Linux / WSL):

```bash
source venv/bin/activate
```

### 2.2. Instalar as dependências

Com o ambiente virtual ativado, instale o Flask:

```bash
python -m pip install flask
```

A instalação do Flask também instala automaticamente suas dependências, incluindo o Werkzeug.

### 2.3. Iniciar o servidor

Certifique-se de que os certificados estão na pasta `certificados/` e execute:

```bash
python3 main.py
```

O servidor ficará escutando em todas as interfaces de rede (`0.0.0.0`) na porta **`4433`**.

- Para encerrar o servidor: `Ctrl + C`
- Para sair do ambiente virtual: `deactivate`

### 2.4. Uso de CAs adicionais

Para aceitar certificados emitidos por uma CA adicional durante os testes, basta jogar o arquivo dentro de `certificados/cas_adicionais/` e reiniciar o servidor.

---

## 3. Configuração do Cliente e Acesso (Windows)

Para que o navegador confie no servidor e envie o certificado do cliente durante o *handshake* TLS, é necessário importar os certificados no Windows. 

1. Digite `certmgr.msc` na barra de pesquisa do Windows.
2. **Importar o certificado da CA:**
   - Acesse **Autoridades de Certificação Raiz Confiáveis → Certificados**.
   - Clique com o botão direito → **Todas as Tarefas → Importar...** e selecione `certificados/ca.crt` dos seus arquivos.
3. **Importar o certificado do Cliente:**
   - Acesse **Pessoal → Certificados**.
   - Clique com o botão direito → **Todas as Tarefas → Importar...** e selecione `certificados/client.pfx`.
   - Quando solicitado, informe a senha do keystore: **`1234`**.

### Acessar pelo navegador

Com o servidor em execução, abra o navegador e acesse o IP da máquina servidora na porta `4433`:

```text
https://<IP-DA-MAQUINA>:4433
```

Selecione o certificado do cliente (**Otavio**) quando o navegador solicitar. Caso nenhum certificado ou um certificado não confiável seja enviado, a conexão será recusada e o servidor exibirá o erro no terminal.

---

## 4. Certificados, Keystores e Comandos de Geração

Os certificados e keystores já estão gerados na pasta `certificados/`.

- **Senha dos keystores (`client.pfx` e `server.pfx`):** `1234`

Caso precise gerar os certificados novamente ou atualizar o endereço IP do servidor, utilize os comandos abaixo a partir da pasta raiz do projeto.

### 4.1. Instalação do OpenSSL (Linux/WSL)

```bash
sudo apt install openssl
```

### 4.2. Gerar chave privada e certificado da CA

```bash
openssl genrsa -out certificados/ca.key 4096

openssl req -x509 -new -nodes \
  -key certificados/ca.key \
  -sha256 -days 3650 \
  -out certificados/ca.crt \
  -subj "/CN=Leticia e Otavio" \
  -addext "basicConstraints=critical,CA:TRUE" \
  -addext "keyUsage=critical,keyCertSign,cRLSign"
```

### 4.3. Gerar chaves e CSR (Servidor e Cliente)

**Servidor:**

```bash
openssl genrsa -out certificados/server.key 4096

openssl req -new \
  -key certificados/server.key \
  -out certificados/server.csr \
  -subj "/CN=Servidor"
```

**Cliente:**

```bash
openssl genrsa -out certificados/client.key 4096

openssl req -new \
  -key certificados/client.key \
  -out certificados/client.csr \
  -subj "/CN=Otavio"
```

### 4.4. Definir extensões

*(Obs.: Caso o IP da rede local mude, altere o campo `subjectAltName` abaixo antes de assinar o certificado do servidor. Após essa alteração, é necessário gerar novamente o certificado do servidor, executando o comando da seção 4.5.)*

**Servidor (`certificados/server.ext`):**

```bash
cat > certificados/server.ext <<'EOF'
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=serverAuth
subjectAltName=IP:192.168.18.37
EOF
```

**Cliente (`certificados/client.ext`):**

```bash
cat > certificados/client.ext <<'EOF'
basicConstraints=critical,CA:FALSE
keyUsage=critical,digitalSignature,keyEncipherment
extendedKeyUsage=clientAuth
EOF
```

### 4.5. Assinar os certificados com a CA

**Servidor:**

```bash
openssl x509 -req \
  -in certificados/server.csr \
  -CA certificados/ca.crt \
  -CAkey certificados/ca.key \
  -CAcreateserial \
  -out certificados/server.crt \
  -days 3650 -sha256 \
  -extfile certificados/server.ext
```

**Cliente:**

```bash
openssl x509 -req \
  -in certificados/client.csr \
  -CA certificados/ca.crt \
  -CAkey certificados/ca.key \
  -CAserial certificados/ca.srl \
  -out certificados/client.crt \
  -days 3650 -sha256 \
  -extfile certificados/client.ext
```

### 4.6. Exportar para Keystores (`.pfx`)

Durante a execução dos comandos abaixo, quando solicitado, informe a senha `1234` para os dois keystores.

**Cliente:**

```bash
openssl pkcs12 -export \
  -out certificados/client.pfx \
  -inkey certificados/client.key \
  -in certificados/client.crt \
  -certfile certificados/ca.crt \
  -name "Cliente"
```

**Servidor:**

```bash
openssl pkcs12 -export \
  -out certificados/server.pfx \
  -inkey certificados/server.key \
  -in certificados/server.crt \
  -certfile certificados/ca.crt \
  -name "Servidor"
```