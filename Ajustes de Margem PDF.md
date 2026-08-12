Ajustei a margem inferior do PDF tanto no sistema Desktop (`gerador_pdf.py`) quanto no sistema Web (`pdf.service.ts`):

- **Margem Superior (Topo):** 6 mm
- **Margem Inferior (Base):** 6 mm _(ajustada para ficar exatamente com a mesma distância do topo, descendo a linha de assinaturas para o final da página e aproveitando melhor o espaço)_.

Estou executando a recompilação do executável (`build_exe.ps1`) em segundo plano para atualizar o seu atalho da Área de Trabalho com esse ajuste. Aguarde a conclusão do processo em instantes.

Run build_exe.ps1 finished

🎉 **Atualização e Recompilação Concluídas!**

### 📐 Resumo dos Ajustes de Margem:

1. **Margem Superior (Topo):** **6 mm**
    
2. **Margem Inferior (Base):** **6 mm**
    
    - A linha de assinaturas foi rebaixada para começar em `Y = 278 mm`, permitindo que os nomes dos emissores/clientes fiquem alinhados exatamente a **6 mm da borda final** da folha A4 (297 mm).
    - O topo e a base agora possuem espaçamentos **100% simétricos e equilibrados**.
3. **Atalho da Área de Trabalho Atualizado:**
    
    - O executável foi re-compilado via PyInstaller (`build_exe.ps1`).
    - O atalho `EletroArte` na sua Área de Trabalho já está refletindo esse novo layout simétrico.
-
Ajustei a **Margem Inferior (Base)** exatamente para **5.5 mm** em ambos os geradores (`gerador_pdf.py` e `pdf.service.ts`):

- **Margem Superior (Topo):** 6.0 mm
- **Margem Inferior (Base):** 5.5 mm _(linha de assinaturas posicionada em Y=281.5 mm, finalizando o texto a exatos 5.5 mm do final do papel A4)_

O script de compilação `build_exe.ps1` já está em execução em segundo plano para atualizar o executável e o atalho da sua Área de Trabalho. Assim que for concluído, aviso aqui!

Run build_exe.ps1 for 5.5mm bottom margin finished

✅ **Recompilação concluída com sucesso!**

O executável do sistema e o atalho da sua Área de Trabalho foram atualizados com a nova especificação:

- **Margem Inferior (Base):** **5.5 mm** _(linha de assinaturas posicionada em Y=281.5 mm, com finalização do texto dos nomes a exatos 5.5 mm da borda inferior do papel A4)_
- **Margem Superior (Topo):** **6.0 mm**

O sistema já está pronto para uso direto no atalho da Área de Trabalho!