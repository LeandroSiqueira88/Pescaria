import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from database import EspeciePeixe, LocaisPesca, MateriaisPesca, Captura, Dica, Usuario, db

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    ultimas_capturas = Captura.query.filter_by(usuario_id=current_user.id).order_by(Captura.data_captura.desc()).limit(5).all()
    ultimas_dicas = Dica.query.filter_by(usuario_id=current_user.id).order_by(Dica.data_criacao.desc()).limit(5).all()
    
    return render_template('dashboard.html', 
                           ultimas_capturas=ultimas_capturas, 
                           ultimas_dicas=ultimas_dicas)

@main_bp.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.dashboard'))
    return render_template('admin/dashboard.html')

@main_bp.route('/busca', methods=['GET', 'POST'])
def busca():
    peixe = None
    if request.method == 'POST':
        nome_peixe = request.form.get('nome_peixe')
        if nome_peixe:
            peixe = EspeciePeixe.query.filter(EspeciePeixe.nome_comum.ilike(f'%{nome_peixe}%')).first()
    return render_template('busca.html', peixe=peixe)

@main_bp.route('/peixes/<int:peixe_id>')
def peixe_detalhe(peixe_id):
    peixe = EspeciePeixe.query.get_or_404(peixe_id)
    return render_template('peixe_detalhe.html', peixe=peixe)

@main_bp.route('/registrar-captura', methods=['GET', 'POST'])
@login_required
def registrar_captura():
    especies = EspeciePeixe.query.all()
    if request.method == 'POST':
        especie_id = request.form.get('especie')
        tamanho = request.form.get('tamanho')
        descricao = request.form.get('descricao')
        coordenadas_gps = request.form.get('coordenadas_gps')

        imagem_url = None
        if 'imagem' in request.files:
            file = request.files['imagem']
            if file.filename != '':
                filename = secure_filename(file.filename)
                upload_folder = os.path.join(os.getcwd(), 'static', 'uploads')
                file_path = os.path.join(upload_folder, filename)
                file.save(file_path)
                imagem_url = f'/static/uploads/{filename}'

        if especie_id and tamanho:
            nova_captura = Captura(
                usuario_id=current_user.id,
                especie_id=especie_id,
                tamanho=tamanho,
                imagem_url=imagem_url,
                descricao=descricao,
                coordenadas_gps=coordenadas_gps
            )
            db.session.add(nova_captura)
            db.session.commit()
            flash('Captura registrada com sucesso!', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Por favor, preencha a espécie e o tamanho.')
    return render_template('registrar_captura.html', especies=especies)

@main_bp.route('/dicas', methods=['GET', 'POST'])
def dicas():
    if request.method == 'POST':
        if not current_user.is_authenticated:
            flash('Você precisa estar logado para enviar uma dica.', 'danger')
            return redirect(url_for('auth.login'))
        conteudo_dica = request.form.get('dica')
        if conteudo_dica:
            nova_dica = Dica(
                usuario_id=current_user.id,
                dica=conteudo_dica
            )
            db.session.add(nova_dica)
            db.session.commit()
            flash('Dica enviada com sucesso!', 'success')
            return redirect(url_for('main.dicas'))
    dicas_comunidade = Dica.query.order_by(Dica.data_criacao.desc()).all()
    return render_template('dicas.html', dicas=dicas_comunidade)

@main_bp.route('/perfil/<string:username>')
def perfil(username):
    usuario = Usuario.query.filter_by(username=username).first_or_404()
    capturas_usuario = Captura.query.filter_by(usuario_id=usuario.id).order_by(Captura.data_captura.desc()).all()
    dicas_usuario = Dica.query.filter_by(usuario_id=usuario.id).order_by(Dica.data_criacao.desc()).all()
    return render_template('perfil.html', 
                           usuario=usuario, 
                           capturas=capturas_usuario, 
                           dicas=dicas_usuario)

@main_bp.route('/gerenciar_peixes')
@login_required
def gerenciar_peixes():
    if not current_user.is_admin:
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    peixes = EspeciePeixe.query.all()
    return render_template('admin/gerenciar_peixes.html', peixes=peixes)

@main_bp.route('/deletar_peixe/<int:peixe_id>')
@login_required
def deletar_peixe(peixe_id):
    if not current_user.is_admin:
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    peixe = EspeciePeixe.query.get_or_404(peixe_id)
    db.session.delete(peixe)
    db.session.commit()
    flash('Peixe excluído com sucesso!', 'success')
    return redirect(url_for('main.gerenciar_peixes'))
    
@main_bp.route('/adicionar_peixe', methods=['GET', 'POST'])
@login_required
def adicionar_peixe():
    if not current_user.is_admin:
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        nome_comum = request.form['nome_comum']
        nome_cientifico = request.form['nome_cientifico']
        foto_url = request.form['foto_url']
        habitat = request.form['habitat']
        periodo_atividade = request.form['periodo_atividade']
        tamanho_medio = request.form['tamanho_medio']
        
        novo_peixe = EspeciePeixe(
            nome_comum=nome_comum,
            nome_cientifico=nome_cientifico,
            foto_url=foto_url,
            habitat=habitat,
            periodo_atividade=periodo_atividade,
            tamanho_medio=tamanho_medio
        )
        
        db.session.add(novo_peixe)
        db.session.commit()
        
        flash('Peixe adicionado com sucesso!', 'success')
        return redirect(url_for('main.gerenciar_peixes'))

    return render_template('admin/adicionar_peixe.html')
    
@main_bp.route('/gerenciar_locais')
@login_required
def gerenciar_locais():
    if not current_user.is_admin:
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    locais = LocaisPesca.query.all()
    return render_template('admin/gerenciar_locais.html', locais=locais)

@main_bp.route('/deletar_local/<int:local_id>', methods=['POST'])
@login_required
def deletar_local(local_id):
    if not current_user.is_admin:
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    local = LocaisPesca.query.get_or_404(local_id)
    db.session.delete(local)
    db.session.commit()
    flash('Local excluído com sucesso!', 'success')
    return redirect(url_for('main.gerenciar_locais'))
    
@main_bp.route('/adicionar_local', methods=['GET', 'POST'])
@login_required
def adicionar_local():
    if not current_user.is_admin:
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        nome_local = request.form['nome_local']
        coordenadas_gps = request.form['coordenadas_gps']
        condicoes_ambientais = request.form['condicoes_ambientais']
        
        novo_local = LocaisPesca(
            nome_local=nome_local,
            coordenadas_gps=coordenadas_gps,
            condicoes_ambientais=condicoes_ambientais
        )
        
        db.session.add(novo_local)
        db.session.commit()
        
        flash('Local adicionado com sucesso!', 'success')
        return redirect(url_for('main.gerenciar_locais'))

    return render_template('admin/adicionar_local.html')

@main_bp.route('/adicionar_local_usuario', methods=['GET', 'POST'])
@login_required
def adicionar_local_usuario():
    if request.method == 'POST':
        nome_local = request.form['nome_local']
        coordenadas_gps = request.form['coordenadas_gps']
        condicoes_ambientais = request.form['condicoes_ambientais']

        novo_local = LocaisPesca(
            nome_local=nome_local,
            coordenadas_gps=coordenadas_gps,
            condicoes_ambientais=condicoes_ambientais,
            usuario_id=current_user.id,
            status='pendente'
        )

        db.session.add(novo_local)
        db.session.commit()
        flash('Local de pesca enviado para aprovação!', 'success')
        return redirect(url_for('main.dashboard'))

    return render_template('adicionar_local_usuario.html')

@main_bp.route('/editar_local/<int:local_id>', methods=['GET', 'POST'])
@login_required
def editar_local(local_id):
    if not current_user.is_admin:
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    local = LocaisPesca.query.get_or_404(local_id)

    if request.method == 'POST':
        local.nome_local = request.form['nome_local']
        local.coordenadas_gps = request.form['coordenadas_gps']
        local.condicoes_ambientais = request.form['condicoes_ambientais']
        
        db.session.commit()
        
        flash('Local atualizado com sucesso!', 'success')
        return redirect(url_for('main.gerenciar_locais'))

    return render_template('admin/editar_local.html', local=local)

@main_bp.route('/adicionar_material')
@login_required
def adicionar_material():
    if not current_user.is_admin:
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.dashboard'))
    return "Página de adicionar material (em construção)"

@main_bp.route('/editar_peixe/<int:peixe_id>', methods=['GET', 'POST'])
@login_required
def editar_peixe(peixe_id):
    if not current_user.is_admin:
        flash('Acesso negado.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    peixe = EspeciePeixe.query.get_or_404(peixe_id)

    if request.method == 'POST':
        peixe.nome_comum = request.form['nome_comum']
        peixe.nome_cientifico = request.form['nome_cientifico']
        peixe.foto_url = request.form['foto_url']
        peixe.habitat = request.form['habitat']
        peixe.periodo_atividade = request.form['periodo_atividade']
        peixe.tamanho_medio = request.form['tamanho_medio']
        
        db.session.commit()
        
        flash('Peixe atualizado com sucesso!', 'success')
        return redirect(url_for('main.gerenciar_peixes'))

    return render_template('admin/editar_peixe.html', peixe=peixe)
    
@main_bp.route('/editar-captura/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_captura(id):
    captura = Captura.query.get_or_404(id)
    if captura.usuario_id != current_user.id:
        flash('Você não tem permissão para editar esta captura.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    especies = EspeciePeixe.query.order_by(EspeciePeixe.nome_comum).all()
    
    if request.method == 'POST':
        captura.especie_id = request.form.get('especie')
        tamanho = request.form.get('tamanho')
        captura.imagem_url = request.form.get('imagem_url')
        captura.descricao = request.form.get('descricao')
        captura.coordenadas_gps = request.form.get('coordenadas_gps')
        
        db.session.commit()
        flash('Captura atualizada com sucesso!', 'success')
        return redirect(url_for('main.dashboard'))
    
    return render_template('editar_captura.html', captura=captura, especies=especies)

@main_bp.route('/excluir-captura/<int:id>', methods=['POST'])
@login_required
def excluir_captura(id):
    captura = Captura.query.get_or_404(id)
    if captura.usuario_id != current_user.id:
        flash('Você não tem permissão para excluir esta captura.', 'danger')
        return redirect(url_for('main.dashboard'))
        
    db.session.delete(captura)
    db.session.commit()
    flash('Captura excluída com sucesso!', 'success')
    return redirect(url_for('main.dashboard'))

@main_bp.route('/minhas-capturas')
@login_required
def minhas_capturas():
    todas_capturas = Captura.query.filter_by(usuario_id=current_user.id).order_by(Captura.data_captura.desc()).all()
    return render_template('minhas_capturas.html', todas_capturas=todas_capturas)

@main_bp.route('/mapa')
@login_required
def mapa():
    locais = LocaisPesca.query.all()
    return render_template('mapa.html', locais=locais)

@main_bp.route('/materiais')
@login_required
def ver_materiais():
    materiais = MateriaisPesca.query.all()
    return render_template('ver_materiais.html', materiais=materiais)

@main_bp.route('/salvar_localizacao', methods=['POST'])
@login_required
def salvar_localizacao():
    data = request.get_json()
    lat = data.get("latitude")
    lon = data.get("longitude")

    if lat and lon:
        current_user.coordenadas_gps = f"{lat},{lon}"
        db.session.commit()
        return jsonify({"message": "Localização salva no seu perfil!"})
    return jsonify({"message": "Erro: localização inválida."}), 400