from django.shortcuts import render, redirect
from django.views import View
from .services import perform_audit_comparison

class Auditory_View(View):
    def get(self, request):
        data_prev = request.session.get('df_previous')
        data_curr = request.session.get('df_current')

        if not data_prev or not data_curr:
            return render(request, 'auditoria/auditory.html')

        audit_result = perform_audit_comparison(data_prev, data_curr)
        results = audit_result['results']

        # Capture filter parameters
        filter_type = request.GET.get('filter_type', 'All')
        search_query = request.GET.get('search_query', '')

        filtered_table = results

        # Filtering logic with English criteria
        if filter_type == 'Project' and search_query:
            filtered_table = [item for item in results if item.get('Projeto') == search_query]
        
        elif filter_type == 'Category' and search_query:
            filtered_table = [item for item in results if search_query.lower() in str(item.get('category', '')).lower()]
        
        elif filter_type == 'Date' and search_query:
            filtered_table = [item for item in results if search_query in str(item.get('date', ''))]
        
        elif filter_type == 'Delta' and search_query:
            if search_query == 'positive':
                filtered_table = [item for item in results if item.get('Delta', 0) >= 0]
            elif search_query == 'negative':
                filtered_table = [item for item in results if item.get('Delta', 0) < 0]

        # Generate unique project list for the dropdown
        projects_list = sorted(list(set(item.get('Projeto') for item in results if item.get('Projeto'))))

        context = {
            'discrepancies_count': len(filtered_table),
            'audit_table': filtered_table,
            'projects_list': projects_list,
            'filter_type': filter_type,
            'search_query': search_query,
        }

        return render(request, 'auditoria/auditory.html', context)