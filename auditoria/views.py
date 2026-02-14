from django.shortcuts import render, redirect
from django.views import View
from auditoria.forms import Data_Bases_Forms
from auditoria.services import processar_auditoria_completa

class HomeView(View):
    def get(self,request) -> render:
        return render(request, template_name='auditoria/base.html')
    
class Data_Bases_View(View):
    def get(self, request) -> render:
        form = Data_Bases_Forms()
        return render(request,'auditoria/database.html', {'form': form})
    
    def post(self, request):
        # 1. Instancia o formulário com os arquivos (request.FILES)
        form = Data_Bases_Forms(request.POST, request.FILES)

        if form.is_valid():
            # 2. Coleta os dados validados
            f_ant = request.FILES.get('previous_file')
            f_atu = request.FILES.get('current_file')
            taxa = form.cleaned_data['taxa_adm']

            # 3. Executa o "trabalho pesado" no services.py
            resultado = processar_auditoria_completa(f_ant, f_atu, taxa)

            # 4. Salva o resultado na sessão (memória temporária do navegador)
            request.session['resultado_auditoria'] = resultado

            # 5. Redireciona o usuário para a URL da aba de Auditoria
            # Certifique-se de que o 'name' na sua urls.py seja 'auditoria'
            return redirect('auditoria_resultado') 

        return render(request, 'auditoria/database.html', {'form': form})
    
class Auditory_Result_View(View):
    def get(self, request):
        # 1. Recupera os dados da sessão
        resultado = request.session.get('resultado_auditoria')

        # 2. Se o usuário tentar acessar a página sem processar nada, manda de volta
        if not resultado:
            return render(request, 'auditoria/auditory.html')
        #redirect('database')

        # 3. Renderiza a página de auditoria com os dados
        return render(request, 'auditoria/auditory.html', {'dados': resultado})