import { useState } from 'react';
import './App.css';

function App() {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState('');
  const [downloadUrl, setDownloadUrl] = useState('');

  const handleUpload = async () => {
    if (!file) {
      setStatus('Selecciona un archivo primero');
      return;
    }

    setStatus('Procesando...');
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('https://TU_BACKEND_URL/convert-audio-to-midi', {
        method: 'POST',
        body: formData,
      });

      if (response.headers.get('content-type')?.includes('application/json')) {
        const error = await response.json();
        setStatus(error.error || 'Error desconocido');
        setDownloadUrl('');
      } else {
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        setDownloadUrl(url);
        setStatus('Conversión exitosa 🎵');
      }
    } catch (err) {
      setStatus('Error al conectar con el servidor');
      setDownloadUrl('');
    }
  };

  return (
    <div className="App">
      <h1>Convertidor de Audio a MIDI</h1>
      <input type="file" accept=".mp3,.wav" onChange={(e) => setFile(e.target.files[0])} />
      <button onClick={handleUpload}>Convertir</button>
      <p>{status}</p>
      {downloadUrl && (
        <a href={downloadUrl} download="resultado.mid">
          Descargar MIDI
        </a>
      )}
    </div>
  );
}

export default App;