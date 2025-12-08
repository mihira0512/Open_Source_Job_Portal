import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

const JobList = () => {
  const [searchParams, setSearchParams] = useState({
    position: '',
    location: '',
    page: 1,
  })

  const { data: jobsData, isLoading, error } = useQuery({
    queryKey: ['jobs', searchParams],
    queryFn: async () => {
      const response = await axios.get(`${API_BASE_URL}/jobs/`, {
        params: searchParams,
        headers: {
          Authorization: `Bearer ${localStorage.getItem('access_token')}`,
        },
      })
      return response.data
    },
  })

  const handleSearch = (e) => {
    e.preventDefault()
    setSearchParams({ ...searchParams, page: 1 })
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-8 px-4">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            🚀 Find Your Dream Job
          </h1>
          <p className="text-gray-600">Explore thousands of opportunities tailored to you</p>
        </div>

        {/* Search Bar */}
        <form onSubmit={handleSearch} className="mb-8 bg-white rounded-lg shadow-lg p-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <input
              type="text"
              placeholder="Job title, keywords..."
              className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              value={searchParams.position}
              onChange={(e) => setSearchParams({ ...searchParams, position: e.target.value })}
            />
            <input
              type="text"
              placeholder="Location"
              className="px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              value={searchParams.location}
              onChange={(e) => setSearchParams({ ...searchParams, location: e.target.value })}
            />
            <button
              type="submit"
              className="bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-6 rounded-lg transition duration-200 shadow-md hover:shadow-lg"
            >
              🔍 Search Jobs
            </button>
          </div>
        </form>

        {/* Results */}
        {isLoading ? (
          <div className="text-center py-12">
            <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-blue-600 mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading jobs...</p>
          </div>
        ) : error ? (
          <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
            <p className="text-red-600">Error loading jobs. Please try again.</p>
          </div>
        ) : (
          <div className="space-y-4">
            {jobsData?.results?.map((job) => (
              <Link
                key={job.id}
                to={`/jobs/${job.id}`}
                className="block bg-white rounded-lg shadow-md hover:shadow-xl transition duration-200 p-6 border-l-4 border-blue-500"
              >
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <h3 className="text-xl font-bold text-gray-900 mb-2 hover:text-blue-600">
                      {job.title}
                    </h3>
                    <div className="flex items-center gap-4 text-sm text-gray-600 mb-3">
                      <span className="flex items-center">
                        🏢 {job.company_name}
                      </span>
                      <span className="flex items-center">
                        📍 {job.location}
                      </span>
                      {job.remote_work && (
                        <span className="bg-green-100 text-green-700 px-2 py-1 rounded-full text-xs font-semibold">
                          🏠 Remote
                        </span>
                      )}
                    </div>
                    <p className="text-gray-700 line-clamp-2 mb-3">
                      {job.description}
                    </p>
                    <div className="flex items-center gap-3 flex-wrap">
                      {job.type && (
                        <span className="bg-blue-100 text-blue-700 px-3 py-1 rounded-full text-xs font-semibold">
                          {job.type === '1' ? 'Full Time' : job.type === '2' ? 'Part Time' : 'Internship'}
                        </span>
                      )}
                      {job.category && (
                        <span className="bg-purple-100 text-purple-700 px-3 py-1 rounded-full text-xs font-semibold">
                          {job.category}
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="text-right ml-4">
                    {job.salary > 0 && (
                      <div className="text-lg font-bold text-green-600 mb-2">
                        {job.salary_currency} {job.salary.toLocaleString()}
                        {job.salary_max && ` - ${job.salary_max.toLocaleString()}`}
                      </div>
                    )}
                    <div className="text-xs text-gray-500">
                      Posted {new Date(job.created_at).toLocaleDateString()}
                    </div>
                  </div>
                </div>
              </Link>
            ))}

            {jobsData?.results?.length === 0 && (
              <div className="text-center py-12 bg-white rounded-lg shadow">
                <p className="text-gray-600 text-lg">No jobs found. Try adjusting your search criteria.</p>
              </div>
            )}
          </div>
        )}

        {/* Pagination */}
        {jobsData?.count > 20 && (
          <div className="mt-8 flex justify-center gap-2">
            <button
              onClick={() => setSearchParams({ ...searchParams, page: searchParams.page - 1 })}
              disabled={searchParams.page === 1}
              className="px-4 py-2 bg-white rounded-lg shadow hover:shadow-md disabled:opacity-50 disabled:cursor-not-allowed"
            >
              ← Previous
            </button>
            <span className="px-4 py-2 bg-white rounded-lg shadow">
              Page {searchParams.page}
            </span>
            <button
              onClick={() => setSearchParams({ ...searchParams, page: searchParams.page + 1 })}
              disabled={!jobsData?.next}
              className="px-4 py-2 bg-white rounded-lg shadow hover:shadow-md disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Next →
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

export default JobList
