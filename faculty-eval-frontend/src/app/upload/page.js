"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

export default function UploadPage() {
  const router = useRouter();
  const [form, setForm] = useState({
    name: "",
    subject: "",
    level: "",
    experience: "",
    file: null,
  });
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  function handleChange(e) {
    const { name, value, files } = e.target;
    setForm({ ...form, [name]: files ? files[0] : value });
    setError("");
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setUploading(true);
    setProgress(0);
    setError("");
    setStatus("Uploading file and starting evaluation (this can take 1–3 minutes)...");

    try {
      const data = new FormData();
      data.append("name", form.name);
      data.append("subject", form.subject);
      data.append("level", form.level);
      data.append("experience", form.experience);
      data.append("file", form.file);

      // Simulate progress (backend is doing heavy processing: Whisper + LLM + analysis)
      const progressInterval = setInterval(() => {
        setProgress((prev) => {
          // Cap at 95% until backend responds
          if (prev >= 95) {
            clearInterval(progressInterval);
            return prev;
          }
          return prev + 10;
        });
      }, 500);

      const response = await fetch("http://127.0.0.1:8000/upload", {
        method: "POST",
        body: data,
      });

      clearInterval(progressInterval);
      setProgress(100);
      setStatus("Finalizing evaluation and preparing report...");

      if (!response.ok) {
        let message = "Upload failed";
        try {
          const errorData = await response.json();
          if (errorData && errorData.detail) {
            message = `Evaluation failed: ${errorData.detail}`;
          }
        } catch {
          // ignore JSON parse errors
        }
        throw new Error(message);
      }

      const result = await response.json();
      
      // Redirect to report page
      if (result.evaluation_id) {
        router.push(`/report/${result.evaluation_id}`);
      } else {
        router.push("/dashboard");
      }
    } catch (err) {
      setError(err.message || "An error occurred during upload");
      setStatus("Evaluation failed. Please fix the issue shown above and try again.");
      setProgress(100);
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-2xl p-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">
            Faculty Teaching Demo Upload
          </h1>
          <p className="text-gray-600">
            Upload your audio or video teaching demonstration for AI evaluation
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Full Name
            </label>
            <input
              name="name"
              placeholder="Enter your full name"
              className="w-full border-2 border-gray-300 rounded-lg px-4 py-3 focus:border-blue-500 focus:outline-none transition"
              onChange={handleChange}
              value={form.name}
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Subject
            </label>
            <input
              name="subject"
              placeholder="e.g., Mathematics, Physics, Computer Science"
              className="w-full border-2 border-gray-300 rounded-lg px-4 py-3 focus:border-blue-500 focus:outline-none transition"
              onChange={handleChange}
              value={form.subject}
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Teaching Level
            </label>
            <select
              name="level"
              className="w-full border-2 border-gray-300 rounded-lg px-4 py-3 focus:border-blue-500 focus:outline-none transition"
              onChange={handleChange}
              value={form.level}
              required
            >
              <option value="">Select teaching level</option>
              <option value="School">School</option>
              <option value="UG">Undergraduate</option>
              <option value="PG">Postgraduate</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Experience (years)
            </label>
            <input
              type="number"
              name="experience"
              placeholder="Years of teaching experience"
              min="0"
              className="w-full border-2 border-gray-300 rounded-lg px-4 py-3 focus:border-blue-500 focus:outline-none transition"
              onChange={handleChange}
              value={form.experience}
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Upload Audio or Video
            </label>
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-blue-500 transition">
              <input
                type="file"
                name="file"
                accept="audio/*,video/*"
                className="hidden"
                id="file-upload"
                onChange={handleChange}
                required
              />
              <label
                htmlFor="file-upload"
                className="cursor-pointer flex flex-col items-center"
              >
                <svg
                  className="w-12 h-12 text-gray-400 mb-2"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                  />
                </svg>
                <span className="text-gray-600">
                  {form.file ? form.file.name : "Click to upload or drag and drop"}
                </span>
                <span className="text-sm text-gray-500 mt-1">
                  MP3, WAV, MP4, WEBM (Max 500MB)
                </span>
              </label>
            </div>
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm whitespace-pre-line">
              {error}
            </div>
          )}

          {uploading && (
            <div className="space-y-2">
              <div className="flex justify-between text-sm text-gray-600">
                <span>{status || "Uploading and processing..."}</span>
                <span>{progress}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div
                  className="bg-blue-600 h-3 rounded-full transition-all duration-300"
                  style={{ width: `${progress}%` }}
                ></div>
              </div>
            </div>
          )}

          {!uploading && status && !error && (
            <div className="text-xs text-gray-500 mb-2">{status}</div>
          )}

          <button
            type="submit"
            disabled={uploading}
            className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white py-3 rounded-lg font-semibold hover:from-blue-700 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition shadow-lg"
          >
            {uploading ? "Processing..." : "Submit for Evaluation"}
          </button>
        </form>

        <div className="mt-6 text-center">
          <a
            href="/dashboard"
            className="text-blue-600 hover:text-blue-800 text-sm font-medium"
          >
            View Dashboard →
          </a>
        </div>
      </div>
    </div>
  );
}
