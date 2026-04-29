import Link from "next/link";

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex flex-col items-center justify-center p-4">
      <div className="text-center max-w-3xl">
        <h1 className="text-5xl font-bold text-gray-800 mb-4">
          AI-Powered Faculty Interview
          <br />
          Evaluation System
        </h1>
        <p className="text-xl text-gray-600 mb-8">
          Replace human interview panels with an explainable, rubric-based AI system
          that evaluates teaching demonstrations across five key dimensions.
        </p>
        <div className="flex gap-4 justify-center flex-wrap">
          <Link
            href="/upload"
            className="bg-blue-600 text-white px-8 py-4 rounded-lg font-semibold hover:bg-blue-700 transition shadow-lg text-lg"
          >
            Upload Teaching Demo
          </Link>
          <Link
            href="/dashboard"
            className="bg-white text-blue-600 px-8 py-4 rounded-lg font-semibold hover:bg-gray-50 transition shadow-lg text-lg border-2 border-blue-600"
          >
            View Dashboard
          </Link>
        </div>
        <div className="mt-12 grid grid-cols-1 md:grid-cols-5 gap-4 text-left">
          <div className="bg-white rounded-lg p-4 shadow-md">
            <div className="text-2xl font-bold text-blue-600 mb-2">25%</div>
            <div className="text-sm text-gray-600">Communication & Delivery</div>
          </div>
          <div className="bg-white rounded-lg p-4 shadow-md">
            <div className="text-2xl font-bold text-green-600 mb-2">25%</div>
            <div className="text-sm text-gray-600">Teaching Quality</div>
          </div>
          <div className="bg-white rounded-lg p-4 shadow-md">
            <div className="text-2xl font-bold text-yellow-600 mb-2">20%</div>
            <div className="text-sm text-gray-600">Subject Competency</div>
          </div>
          <div className="bg-white rounded-lg p-4 shadow-md">
            <div className="text-2xl font-bold text-purple-600 mb-2">15%</div>
            <div className="text-sm text-gray-600">Bloom's Taxonomy</div>
          </div>
          <div className="bg-white rounded-lg p-4 shadow-md">
            <div className="text-2xl font-bold text-indigo-600 mb-2">15%</div>
            <div className="text-sm text-gray-600">GAPE 4.0</div>
          </div>
        </div>
      </div>
    </div>
  );
}
