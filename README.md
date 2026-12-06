# OneTool

**OneTool v1.0.0** — diagnóstico de Wi-Fi e rede local para Android/Termux.

Projeto independente, sem necessidade de adaptador USB ou OTG.

## Recursos

- Informações da conexão Wi-Fi via Termux:API
- Estado do sinal recebido pelo Android
- Interfaces e endereços IP
- Rotas e gateway, quando expostos pelo sistema
- Informações DNS disponíveis
- Verificação do estado de root
- Exportação de relatórios JSON
- Interface de terminal com Rich
- Opções `--version`, `--smoke`, `--quiet`, `--debug`, `--trace` e `--report`

## Instalação

```bash
pkg install python termux-api
python -m pip install rich
git clone https://github.com/PedroCaioTWRP/OneTool.git
cd OneTool
chmod +x onetool.py
python onetool.py
```

O aplicativo Termux:API também precisa estar instalado para consultar
informações Wi-Fi.

## Uso

```bash
python onetool.py
python onetool.py --version
python onetool.py --smoke
python onetool.py --report
python onetool.py --debug
```

## Segurança e limitações

O OneTool realiza diagnósticos locais e operações de leitura.
Não implementa quebra de senhas, captura de credenciais, injeção
de quadros ou desautenticação.

O Android pode limitar informações de Wi-Fi, DNS e interfaces.
Root não garante acesso a recursos especiais do driver Wi-Fi.

## Testes

```bash
python -m unittest discover -s tests -v
```

## Licença

MIT
