// Função para registrar entrada
function registrarEntrada() {
    const placa = document.getElementById('fluxo-placa').value.trim().toUpperCase();
    const tipo_vaga = document.getElementById('fluxo-vaga').value;

    if (!placa) {
        alert('Por favor, digite a placa!');
        return;
    }

    fetch('/api/entrada', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ placa, tipo_vaga })
    })
    .then(response => response.json())
    .then(data => {
        alert(data.mensagem);
        if (data.status === 'sucesso') {
            document.getElementById('fluxo-placa').value = '';
        }
    })
    .catch(error => {
        console.error('Erro:', error);
        alert('Erro ao registrar entrada. Verifique o console.');
    });
}

// Função para registrar saída
function registrarSaida() {
    const placa = document.getElementById('fluxo-placa').value.trim().toUpperCase();

    if (!placa) {
        alert('Por favor, digite a placa!');
        return;
    }

    fetch('/api/saida', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ placa })
    })
    .then(response => response.json())
    .then(data => {
        alert(data.mensagem);
        if (data.status === 'sucesso') {
            document.getElementById('fluxo-placa').value = '';
        }
    })
    .catch(error => {
        console.error('Erro:', error);
        alert('Erro ao registrar saída. Verifique o console.');
    });
}

// Função para cadastrar cliente
function cadastrarCliente(event) {
    event.preventDefault();

    const dados = {
        nome: document.getElementById('cad-nome').value.trim(),
        telefone: document.getElementById('cad-tel').value.trim(),
        plano: document.getElementById('cad-plano').value,
        placa: document.getElementById('cad-placa').value.trim().toUpperCase(),
        modelo: document.getElementById('cad-modelo').value.trim(),
        cor: document.getElementById('cad-cor').value.trim(),
        tipo: document.getElementById('cad-tipo').value
    };

    if (!dados.nome) {
        alert('Por favor, informe o nome do cliente!');
        return;
    }

    if (!dados.placa) {
        alert('Por favor, informe a placa do veículo!');
        return;
    }

    fetch('/api/cadastro', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(dados)
    })
    .then(response => response.json())
    .then(data => {
        alert(data.mensagem);
        if (data.status === 'sucesso') {
            document.getElementById('form-cadastro').reset();
        }
    })
    .catch(error => {
        console.error('Erro:', error);
        alert('Erro ao cadastrar. Verifique o console.');
    });
}