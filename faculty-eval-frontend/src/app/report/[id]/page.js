"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  LineChart,
  Line,
} from "recharts";

const COLORS = ["#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6"];

export default function ReportPage() {
  const params = useParams();
  const router = useRouter();
  const [evaluation, setEvaluation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (params.id) {
      fetchEvaluation(params.id);
    }
  }, [params.id]);

  async function fetchEvaluation(id) {
    try {
      const response = await fetch(`http://127.0.0.1:8000/evaluations/${id}`);
      if (!response.ok) throw new Error("Failed to fetch evaluation");
      const data = await response.json();
      setEvaluation(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function getRecommendationBadge(recommendation) {
    if (!recommendation) return null;
    const status = recommendation.status || "Unknown";
    const colors = {
      Hire: "bg-green-100 text-green-800 border-green-300",
      "Manual Review": "bg-yellow-100 text-yellow-800 border-yellow-300",
      "Not Recommended": "bg-red-100 text-red-800 border-red-300",
    };
    const color = colors[status] || "bg-gray-100 text-gray-800 border-gray-300";

    return (
      <div className="flex items-center gap-4">
        <span
          className={`px-4 py-2 rounded-full text-sm font-semibold border ${color}`}
        >
          {status}
        </span>
        <span className="text-sm text-gray-600">
          Confidence: {recommendation.confidence || "N/A"}
        </span>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading report...</p>
        </div>
      </div>
    );
  }

  if (error || !evaluation) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <p className="text-red-600 mb-4">{error || "Report not found"}</p>
          <Link
            href="/dashboard"
            className="text-blue-600 hover:text-blue-800"
          >
            ← Back to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  const dimensions = evaluation.dimensions || {};
  const finalScore = evaluation.final_score || 0;
  const recommendation = evaluation.recommendation || {};
  const candidateInfo = evaluation.candidate_info || {};

  // Prepare data for charts
  const pillarData = [
    {
      name: "Communication & Delivery",
      score: dimensions.communication_delivery?.score || 0,
      max: 10,
      weight: "25%",
    },
    {
      name: "Teaching Quality",
      score: dimensions.teaching_quality?.score || 0,
      max: 10,
      weight: "25%",
    },
    {
      name: "Subject Competency",
      score: dimensions.subject_competency?.score || 0,
      max: 10,
      weight: "20%",
    },
    {
      name: "Bloom's Taxonomy",
      score: dimensions.blooms_taxonomy?.score || 0,
      max: 10,
      weight: "15%",
    },
    {
      name: "GAPE 4.0",
      score: dimensions.gape_4_0?.score || 0,
      max: 10,
      weight: "15%",
    },
  ];

  const bloomsDistribution =
    dimensions.blooms_taxonomy?.details?.distribution || {};
  const bloomsData = [
    { name: "Remember", value: bloomsDistribution.remember || 0 },
    { name: "Understand", value: bloomsDistribution.understand || 0 },
    { name: "Apply", value: bloomsDistribution.apply || 0 },
    { name: "Analyze", value: bloomsDistribution.analyze || 0 },
    { name: "Evaluate", value: bloomsDistribution.evaluate || 0 },
    { name: "Create", value: bloomsDistribution.create || 0 },
  ];

  const radarData = pillarData.map((item) => ({
    dimension: item.name.split(" ")[0], // Short name
    score: item.score,
    fullMark: 10,
  }));

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50 p-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <div className="flex justify-between items-start mb-4">
            <div>
              <h1 className="text-4xl font-bold text-gray-800 mb-2">
                Evaluation Report
              </h1>
              <p className="text-gray-600">
                {candidateInfo.name || "Candidate"} - {candidateInfo.subject || "Subject"}
              </p>
            </div>
            <Link
              href="/dashboard"
              className="text-blue-600 hover:text-blue-800 font-medium"
            >
              ← Back to Dashboard
            </Link>
          </div>

          {/* Score Card */}
          <div className="bg-white rounded-xl shadow-lg p-6 mb-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 mb-2">Overall Score</p>
                <div className="flex items-baseline gap-2">
                  <span className="text-5xl font-bold text-gray-800">
                    {finalScore.toFixed(1)}
                  </span>
                  <span className="text-2xl text-gray-500">/ 100</span>
                </div>
              </div>
              <div className="text-right">
                {getRecommendationBadge(recommendation)}
              </div>
            </div>
            {/* Progress Bar */}
            <div className="mt-4">
              <div className="w-full bg-gray-200 rounded-full h-4">
                <div
                  className="bg-gradient-to-r from-blue-600 to-indigo-600 h-4 rounded-full transition-all duration-500"
                  style={{ width: `${finalScore}%` }}
                ></div>
              </div>
            </div>
          </div>
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Pillar Scores Bar Chart */}
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h2 className="text-xl font-bold text-gray-800 mb-4">
              Evaluation Pillars
            </h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={pillarData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis
                  dataKey="name"
                  angle={-45}
                  textAnchor="end"
                  height={100}
                  fontSize={12}
                />
                <YAxis domain={[0, 10]} />
                <Tooltip />
                <Legend />
                <Bar dataKey="score" fill="#3B82F6" name="Score (0-10)" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Radar Chart */}
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h2 className="text-xl font-bold text-gray-800 mb-4">
              Performance Radar
            </h2>
            <ResponsiveContainer width="100%" height={300}>
              <RadarChart data={radarData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="dimension" />
                <PolarRadiusAxis angle={90} domain={[0, 10]} />
                <Radar
                  name="Score"
                  dataKey="score"
                  stroke="#3B82F6"
                  fill="#3B82F6"
                  fillOpacity={0.6}
                />
                <Tooltip />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Bloom's Taxonomy Pie Chart */}
        <div className="bg-white rounded-xl shadow-lg p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-800 mb-4">
            Bloom's Taxonomy Distribution
          </h2>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={bloomsData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) =>
                    `${name}: ${(percent * 100).toFixed(0)}%`
                  }
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {bloomsData.map((entry, index) => (
                    <Cell
                      key={`cell-${index}`}
                      fill={COLORS[index % COLORS.length]}
                    />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
            <div className="flex flex-col justify-center">
              <div className="space-y-3">
                {bloomsData.map((item, index) => (
                  <div key={item.name} className="flex items-center gap-3">
                    <div
                      className="w-4 h-4 rounded"
                      style={{
                        backgroundColor: COLORS[index % COLORS.length],
                      }}
                    ></div>
                    <span className="text-sm font-medium text-gray-700">
                      {item.name}
                    </span>
                    <span className="text-sm text-gray-600 ml-auto">
                      {item.value}%
                    </span>
                  </div>
                ))}
              </div>
              <div className="mt-6 p-4 bg-blue-50 rounded-lg">
                <p className="text-sm text-gray-700">
                  <strong>Higher-Order Thinking:</strong>{" "}
                  {dimensions.blooms_taxonomy?.details?.higher_order_ratio || 0}%
                  (Analyze + Evaluate + Create)
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Detailed Breakdown */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Communication & Delivery */}
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h3 className="text-lg font-bold text-gray-800 mb-4">
              Communication & Delivery (25%)
            </h3>
            <div className="mb-4">
              <div className="flex justify-between mb-2">
                <span className="text-sm text-gray-600">Score</span>
                <span className="text-2xl font-bold text-gray-800">
                  {dimensions.communication_delivery?.score?.toFixed(1) || 0}/10
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div
                  className="bg-blue-600 h-3 rounded-full"
                  style={{
                    width: `${
                      ((dimensions.communication_delivery?.score || 0) / 10) *
                      100
                    }%`,
                  }}
                ></div>
              </div>
            </div>
            {dimensions.communication_delivery?.has_video && (
              <p className="text-xs text-green-600 mb-2">✓ Video analysis included</p>
            )}
            {!dimensions.communication_delivery?.has_video && (
              <p className="text-xs text-gray-500 mb-2">Audio-only evaluation</p>
            )}
            <div className="mt-4">
              <p className="text-sm font-semibold text-gray-700 mb-2">Issues:</p>
              <ul className="text-sm text-gray-600 space-y-1">
                {(dimensions.communication_delivery?.issues || []).slice(0, 3).map(
                  (issue, idx) => (
                    <li key={idx}>• {issue}</li>
                  )
                )}
              </ul>
            </div>
          </div>

          {/* Teaching Quality */}
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h3 className="text-lg font-bold text-gray-800 mb-4">
              Teaching Quality (25%)
            </h3>
            <div className="mb-4">
              <div className="flex justify-between mb-2">
                <span className="text-sm text-gray-600">Score</span>
                <span className="text-2xl font-bold text-gray-800">
                  {dimensions.teaching_quality?.score?.toFixed(1) || 0}/10
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div
                  className="bg-green-600 h-3 rounded-full"
                  style={{
                    width: `${
                      ((dimensions.teaching_quality?.score || 0) / 10) * 100
                    }%`,
                  }}
                ></div>
              </div>
            </div>
            <div className="mt-4">
              <p className="text-sm font-semibold text-gray-700 mb-2">Strengths:</p>
              <ul className="text-sm text-gray-600 space-y-1">
                {(dimensions.teaching_quality?.details?.strengths || []).slice(0, 2).map(
                  (strength, idx) => (
                    <li key={idx}>✓ {strength}</li>
                  )
                )}
              </ul>
            </div>
          </div>

          {/* Subject Competency */}
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h3 className="text-lg font-bold text-gray-800 mb-4">
              Subject Competency (20%)
            </h3>
            <div className="mb-4">
              <div className="flex justify-between mb-2">
                <span className="text-sm text-gray-600">Score</span>
                <span className="text-2xl font-bold text-gray-800">
                  {dimensions.subject_competency?.score?.toFixed(1) || 0}/10
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div
                  className="bg-yellow-600 h-3 rounded-full"
                  style={{
                    width: `${
                      ((dimensions.subject_competency?.score || 0) / 10) * 100
                    }%`,
                  }}
                ></div>
              </div>
            </div>
            {dimensions.subject_competency?.details?.errors?.length > 0 && (
              <div className="mt-4">
                <p className="text-sm font-semibold text-red-700 mb-2">Errors Detected:</p>
                <ul className="text-sm text-red-600 space-y-1">
                  {dimensions.subject_competency.details.errors.slice(0, 2).map(
                    (error, idx) => (
                      <li key={idx}>⚠ {error}</li>
                    )
                  )}
                </ul>
              </div>
            )}
          </div>

          {/* GAPE 4.0 */}
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h3 className="text-lg font-bold text-gray-800 mb-4">
              GAPE 4.0 Pedagogy (15%)
            </h3>
            <div className="mb-4">
              <div className="flex justify-between mb-2">
                <span className="text-sm text-gray-600">Score</span>
                <span className="text-2xl font-bold text-gray-800">
                  {dimensions.gape_4_0?.score?.toFixed(1) || 0}/10
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3">
                <div
                  className="bg-purple-600 h-3 rounded-full"
                  style={{
                    width: `${
                      ((dimensions.gape_4_0?.score || 0) / 10) * 100
                    }%`,
                  }}
                ></div>
              </div>
            </div>
            <div className="mt-4">
              <p className="text-sm font-semibold text-gray-700 mb-2">Feedback:</p>
              <ul className="text-sm text-gray-600 space-y-1">
                {(dimensions.gape_4_0?.details?.feedback || []).slice(0, 2).map(
                  (feedback, idx) => (
                    <li key={idx}>• {feedback}</li>
                  )
                )}
              </ul>
            </div>
          </div>
        </div>

        {/* Transcript Section */}
        {evaluation.transcript && (
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h3 className="text-lg font-bold text-gray-800 mb-4">Transcript</h3>
            <div className="bg-gray-50 rounded-lg p-4 max-h-64 overflow-y-auto">
              <p className="text-sm text-gray-700 whitespace-pre-wrap">
                {evaluation.transcript}
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

