import { useParams } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import axios from 'axios'
import { useState } from 'react'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

const JobDetail = () => {
  const { id } = useParams()
  const [showSuccessMessage, setShowSuccessMessage] = useState(false)

  const { data: job, isLoading, error } = useQuery({
    queryKey: ['job', id],
    queryFn: async () => {
      const response = await axios.get(`${API_BASE_URL}/jobs/${id}/`, {
        headers: {
          Authorization: `Bearer ${localStorage.getItem('access_token')}`,
        },
      })
      return response.data
    },
  })

  const applyMutation = useMutation({
    mutationFn: async () => {
      const response = await axios.post(
        `${API_BASE_URL}/jobs/${id}/apply/`,
        {},
        {
          headers: {
            Authorization: `Bearer ${localStorage.getItem('access_token')}`,
          },
        }
      )
      return response.data
    },
    onSuccess: () => {
      setShowSuccessMessage(true)
      setTimeout(() => setShowSuccessMessage(false), 5000)
    },
  })

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-blue-600"></div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <p className="text-red-600">Error loading job details.</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50 py-8 px-4">
      <div className="max-w-4xl mx-auto">
        {/* Success Message */}
        {showSuccessMessage && (
          <div className="mb-6 bg-green-50 border border-green-200 rounded-lg p-4 animate-pulse">
            <p className="text-green-700 font-semibold">✅ Application submitted successfully!</p>
          </div>
        )}

        {/* Job Header */}
        <div className="bg-white rounded-lg shadow-lg p-8 mb-6">
          <div className="flex justify-between items-start mb-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 mb-2">{job.title}</h1>
              <div className="flex items-center gap-4 text-gray-600">
                <span className="flex items-center">
                  🏢 <span className="ml-1 font-semibold">{job.company_name}</span>
                </span>
                <span className="flex items-center">
                  📍 {job.location}
                </span>
                {job.remote_work && (
                  <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-sm font-semibold">
                    🏠 Remote Available
                  </span>
                )}
              </div>
            </div>
            {job.salary > 0 && (
              <div className="text-right">
                <div className="text-2xl font-bold text-green-600">
                  {job.salary_currency} {job.salary.toLocaleString()}
                  {job.salary_max && ` - ${job.salary_max.toLocaleString()}`}
                </div>
                <div className="text-sm text-gray-500">per year</div>
              </div>
            )}
          </div>

          {/* Tags */}
          <div className="flex items-center gap-3 flex-wrap mb-6">
            <span className="bg-blue-100 text-blue-700 px-3 py-1 rounded-full text-sm font-semibold">
              {job.type === '1' ? '⏰ Full Time' : job.type === '2' ? '⏱️ Part Time' : '🎓 Internship'}
            </span>
            <span className="bg-purple-100 text-purple-700 px-3 py-1 rounded-full text-sm font-semibold">
              📂 {job.category}
            </span>
            {job.experience_required && (
              <span className="bg-orange-100 text-orange-700 px-3 py-1 rounded-full text-sm font-semibold">
                💼 {job.experience_required}
              </span>
            )}
          </div>

          {/* Apply Button */}
          <button
            onClick={() => applyMutation.mutate()}
            disabled={applyMutation.isLoading || job.filled}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-4 px-6 rounded-lg transition duration-200 shadow-lg hover:shadow-xl disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {applyMutation.isLoading
              ? '⏳ Submitting...'
              : job.filled
              ? '🔒 Position Filled'
              : '🚀 Apply Now'}
          </button>
        </div>

        {/* Job Description */}
        <div className="bg-white rounded-lg shadow-lg p-8 mb-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">📋 Job Description</h2>
          <div className="prose max-w-none text-gray-700 whitespace-pre-line">
            {job.description}
          </div>
        </div>

        {/* Company Details */}
        <div className="bg-white rounded-lg shadow-lg p-8 mb-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">🏢 About {job.company_name}</h2>
          <p className="text-gray-700 mb-4">{job.company_description}</p>
          {job.website && (
            <a
              href={job.website}
              target="_blank"
              rel="noopener noreferrer"
              className="text-blue-600 hover:text-blue-700 font-semibold"
            >
              🌐 Visit Company Website →
            </a>
          )}
        </div>

        {/* Skills & Benefits */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Required Skills */}
          {job.skills_required && job.skills_required.length > 0 && (
            <div className="bg-white rounded-lg shadow-lg p-8">
              <h2 className="text-xl font-bold text-gray-900 mb-4">🛠️ Required Skills</h2>
              <div className="flex flex-wrap gap-2">
                {job.skills_required.map((skill, index) => (
                  <span
                    key={index}
                    className="bg-gray-100 text-gray-700 px-3 py-1 rounded-full text-sm"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Benefits */}
          {job.benefits && (
            <div className="bg-white rounded-lg shadow-lg p-8">
              <h2 className="text-xl font-bold text-gray-900 mb-4">✨ Benefits</h2>
              <p className="text-gray-700 whitespace-pre-line">{job.benefits}</p>
            </div>
          )}
        </div>

        {/* Additional Info */}
        <div className="mt-6 bg-white rounded-lg shadow-lg p-8">
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm">
            <div>
              <span className="text-gray-500">Posted:</span>
              <span className="ml-2 font-semibold">
                {new Date(job.created_at).toLocaleDateString()}
              </span>
            </div>
            <div>
              <span className="text-gray-500">Deadline:</span>
              <span className="ml-2 font-semibold">
                {new Date(job.last_date).toLocaleDateString()}
              </span>
            </div>
            <div>
              <span className="text-gray-500">Vacancies:</span>
              <span className="ml-2 font-semibold">{job.vacancy}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default JobDetail
