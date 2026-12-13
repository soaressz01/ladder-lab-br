# Ladder Lab BR

Simulador didático de lógica **Ladder (CLP/PLC)** em Python puro, com
documentação em português, para estudantes de automação industrial
praticarem comandos elétricos e programação de CLP **sem precisar de
hardware**.

> **English summary:** Ladder Lab BR is a dependency-free Python simulator
> for PLC Ladder logic with Portuguese documentation, built for Brazilian
> technical-school students (ETEC/SENAI) who don't have access to PLC
> hardware. It models NO/NC contacts, seal-in motor control, electrical
> interlocking, TON/TOF timers and CTU counters, with runnable examples
> and tests.

## Por que existe

Quem estuda automação em escola técnica no Brasil nem sempre tem um CLP
(Schneider, Siemens, WEG...) disponível fora do laboratório. A maior parte
do material gratuito de Ladder está em inglês e preso a softwares pesados
de fabricante. O Ladder Lab BR é o caminho do meio: código simples,
legível e testável, que roda em qualquer computador com Python e mostra
o comportamento real do ciclo de varredura do CLP — incluindo o selo
(seal-in) que segura o motor ligado depois de soltar o botão Start.

## O que já funciona

- Contatos **NA** (normalmente aberto) e **NF** (normalmente fechado)
- Ligações em série (`And`) e em paralelo (`Or`)
- Bobinas com memória de varredura: o **selo** funciona de verdade
- **Partida direta** de motor (Start/Stop com selo)
- **Reversão com intertravamento** elétrico (avanço × reverso)
- Temporizadores **TON** e **TOF**
- Contador **CTU** por borda de subida, com reset
- Testes automatizados cobrindo cada comportamento acima

## Como usar

Requer Python 3.9+. Sem nenhuma dependência.

```bash
git clone https://github.com/soaressz01/ladder-lab-br.git
cd ladder-lab-br
python examples/partida_direta.py
```

Saída:

```text
Start apertado                         -> Motor LIGADO
Start solto (selo segura)              -> Motor LIGADO
Stop apertado                          -> Motor desligado
Stop solto (não religa sozinho)        -> Motor desligado
```

No seu próprio código:

```python
from ladder_lab import PLC, partida_direta

plc = PLC()
rungs = partida_direta()

plc.set_input("Start", True)
print(plc.scan(rungs))   # {'Motor': True}

plc.set_input("Start", False)
print(plc.scan(rungs))   # {'Motor': True}  <- o selo segurou

plc.set_input("Stop", True)
print(plc.scan(rungs))   # {'Motor': False}
```

## Rodando os testes

```bash
python -m pytest tests/ -q
```

## Roadmap

- [ ] Partida estrela-triângulo com temporizador
- [ ] Blocos de comparação e movimentação (MOV, CMP)
- [ ] Exportar o diagrama Ladder em ASCII/Unicode para o terminal
- [ ] Exercícios guiados estilo ETEC/SENAI (enunciado + gabarito em teste)
- [ ] Interface web simples para montar rungs clicando

## Contribuindo

Issues e pull requests são bem-vindos, principalmente de quem estuda ou
ensina automação. Veja [CONTRIBUTING.md](CONTRIBUTING.md).

## Licença

[MIT](LICENSE) — use, copie e modifique livremente, inclusive em sala
de aula.
