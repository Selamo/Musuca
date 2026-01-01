import librosa
import numpy as np
import crepe
from scipy.io import wavfile
from typing import Dict, Any, List

class TranscriptionService:
    def transcribe_audio(self, audio_path: str) -> Dict[str, Any]:
        """
        Transcribe audio file to notes using CREPE for pitch detection and Librosa for onset.
        """
        try:
            # Load audio using librosa
            y, sr = librosa.load(audio_path)
            
            # Predict pitch using CREPE
            # For performance, we might want to use a smaller model capacity (tiny, small, medium, large, full)
            # and verify step size.
            time, frequency, confidence, activation = crepe.predict(
                y, sr, viterbi=True, step_size=20, model_capacity='small'
            )
            
            # Filter low confidence
            # frequency[confidence < 0.4] = 0 
            
            # Convert Hz to Midi for easier note identification
            # Handle zeros (silence) to avoid log error
            valid_freq_mask = frequency > 0
            midi_notes = np.zeros_like(frequency)
            midi_notes[valid_freq_mask] = librosa.hz_to_midi(frequency[valid_freq_mask])

            # Onset detection for note segmentation
            onset_frames = librosa.onset.onset_detect(y=y, sr=sr)
            onset_times = librosa.frames_to_time(onset_frames, sr=sr)
            
            # Estimate Tempo
            tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
            
            detected_notes = self._segment_notes(time, midi_notes, confidence, onset_times)
            
            return {
                "tempo": float(tempo),
                "notes": detected_notes,
                "confidence_avg": float(np.mean(confidence))
            }

        except Exception as e:
            print(f"Transcription error: {str(e)}")
            # Fallback or re-raise
            return {"error": str(e)}

    def _segment_notes(self, time, midi_pitches, confidence, onsets):
        """Segment continuous pitch estimation into discrete notes based on onsets."""
        notes = []
        # Naive segmentation: just look at the median pitch between onsets
        if len(onsets) < 2:
            return []
            
        for i in range(len(onsets) - 1):
            start = onsets[i]
            end = onsets[i+1]
            
            # Find indices in 'time' array affecting this segment
            # time array from crepe is regularly spaced (step_size=20ms means 50Hz)
            # We can map time to index approx: idx = t * 1000 / 20 = t * 50
            start_idx = int(start * 50)
            end_idx = int(end * 50)
            
            if start_idx >= len(midi_pitches) or end_idx > len(midi_pitches):
                continue
                
            segment_pitches = midi_pitches[start_idx:end_idx]
            segment_conf = confidence[start_idx:end_idx]
            
            # Filter out low confidence frames within segment
            high_conf_pitches = segment_pitches[segment_conf > 0.5]
            
            if len(high_conf_pitches) > 0:
                median_pitch = np.median(high_conf_pitches)
                note_name = librosa.midi_to_note(median_pitch)
                notes.append({
                    "start": float(start),
                    "duration": float(end - start),
                    "pitch_midi": float(median_pitch),
                    "note_name": note_name,
                    "confidence": float(np.mean(segment_conf))
                })
                
        return notes

transcription_service = TranscriptionService()
