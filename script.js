document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('file-input');
    const descriptionInput = document.getElementById('description-input');
    const transcribeBtn = document.getElementById('transcribe-btn');
    const statusText = document.getElementById('status-text');
    const transcriptionOutput = document.getElementById('transcription-output');

    const API_ENDPOINT = 'http://127.0.0.1:5000/transcribe_text';

    async function sendFile() {
        const file = fileInput.files[0];
        if (!file) {
            alert('Por favor, selecione um arquivo.');
            return;
        }

        const formData = new FormData();
        formData.append('file', file);
        
        const description = descriptionInput.value;
        if (description) {
            formData.append('description', description);
        }

        statusText.textContent = 'Processando...';
        transcriptionOutput.textContent = '';

        try {
            const response = await fetch(API_ENDPOINT, {
                method: 'POST',
                body: formData,
            });

            if (response.ok) {
                const data = await response.json();
                statusText.textContent = 'Sucesso!';
                if (data && data.transcription) {
                    transcriptionOutput.textContent = data.transcription;
                    console.log('Nome do arquivo salvo no BD:', data.filename_saved);
                } else {
                    transcriptionOutput.textContent = 'A transcrição não foi retornada.';
                }
            } else {
                const errorData = await response.json();
                statusText.textContent = 'Erro!';
                transcriptionOutput.textContent = `Erro do servidor: ${errorData.error}`;
            }
        } catch (error) {
            statusText.textContent = 'Erro!';
            transcriptionOutput.textContent = `Erro de conexão: ${error}`;
        }
    }

    transcribeBtn.addEventListener('click', sendFile);
});
