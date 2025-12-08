import { useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls'
import { gsap } from 'gsap'
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

const Dashboard3D = () => {
  const mountRef = useRef(null)
  const sceneRef = useRef(null)
  const cameraRef = useRef(null)
  const rendererRef = useRef(null)
  const [selectedMetric, setSelectedMetric] = useState(null)

  // Fetch dashboard data
  const { data: dashboardData, isLoading } = useQuery({
    queryKey: ['dashboard'],
    queryFn: async () => {
      const response = await axios.get(`${API_BASE_URL}/dashboard/jobseeker/`, {
        headers: {
          Authorization: `Bearer ${localStorage.getItem('access_token')}`,
        },
      })
      return response.data
    },
  })

  useEffect(() => {
    if (!mountRef.current || isLoading) return

    // Scene setup
    const scene = new THREE.Scene()
    scene.background = new THREE.Color(0x0f172a) // Dark blue background
    sceneRef.current = scene

    // Camera setup
    const camera = new THREE.PerspectiveCamera(
      75,
      mountRef.current.clientWidth / mountRef.current.clientHeight,
      0.1,
      1000
    )
    camera.position.z = 15
    cameraRef.current = camera

    // Renderer setup
    const renderer = new THREE.WebGLRenderer({ antialias: true })
    renderer.setSize(mountRef.current.clientWidth, mountRef.current.clientHeight)
    renderer.setPixelRatio(window.devicePixelRatio)
    mountRef.current.appendChild(renderer.domElement)
    rendererRef.current = renderer

    // Controls
    const controls = new OrbitControls(camera, renderer.domElement)
    controls.enableDamping = true
    controls.dampingFactor = 0.05
    controls.autoRotate = true
    controls.autoRotateSpeed = 0.5

    // Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.5)
    scene.add(ambientLight)

    const pointLight = new THREE.PointLight(0xffffff, 1)
    pointLight.position.set(10, 10, 10)
    scene.add(pointLight)

    // Create 3D visualization bars for stats
    if (dashboardData?.stats) {
      const stats = dashboardData.stats
      const metrics = [
        { label: 'Total', value: stats.total_applications, color: 0x3b82f6 },
        { label: 'Pending', value: stats.pending, color: 0xfbbf24 },
        { label: 'Accepted', value: stats.accepted, color: 0x10b981 },
        { label: 'Rejected', value: stats.rejected, color: 0xef4444 },
      ]

      metrics.forEach((metric, index) => {
        const height = Math.max(metric.value * 0.5, 0.5)
        const geometry = new THREE.BoxGeometry(2, height, 2)
        const material = new THREE.MeshPhongMaterial({
          color: metric.color,
          emissive: metric.color,
          emissiveIntensity: 0.2,
        })
        const cube = new THREE.Mesh(geometry, material)

        const xPosition = (index - metrics.length / 2) * 4
        cube.position.set(xPosition, height / 2, 0)
        cube.userData = { metric: metric.label, value: metric.value }

        scene.add(cube)

        // Animate entry
        gsap.from(cube.scale, {
          duration: 1,
          y: 0,
          ease: 'elastic.out(1, 0.5)',
          delay: index * 0.2,
        })

        gsap.from(cube.position, {
          duration: 1,
          y: -10,
          ease: 'bounce.out',
          delay: index * 0.2,
        })
      })
    }

    // Create floating particles
    const particlesGeometry = new THREE.BufferGeometry()
    const particlesCount = 1000
    const posArray = new Float32Array(particlesCount * 3)

    for (let i = 0; i < particlesCount * 3; i++) {
      posArray[i] = (Math.random() - 0.5) * 50
    }

    particlesGeometry.setAttribute('position', new THREE.BufferAttribute(posArray, 3))
    const particlesMaterial = new THREE.PointsMaterial({
      size: 0.05,
      color: 0x3b82f6,
      transparent: true,
      opacity: 0.8,
    })

    const particlesMesh = new THREE.Points(particlesGeometry, particlesMaterial)
    scene.add(particlesMesh)

    // Animation loop
    const animate = () => {
      requestAnimationFrame(animate)

      // Rotate particles
      particlesMesh.rotation.y += 0.001

      controls.update()
      renderer.render(scene, camera)
    }

    animate()

    // Handle window resize
    const handleResize = () => {
      if (!mountRef.current) return

      camera.aspect = mountRef.current.clientWidth / mountRef.current.clientHeight
      camera.updateProjectionMatrix()
      renderer.setSize(mountRef.current.clientWidth, mountRef.current.clientHeight)
    }

    window.addEventListener('resize', handleResize)

    // Cleanup
    return () => {
      window.removeEventListener('resize', handleResize')
      mountRef.current?.removeChild(renderer.domElement)
      renderer.dispose()
    }
  }, [dashboardData, isLoading])

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-900">
        <div className="text-white text-2xl">Loading Dashboard...</div>
      </div>
    )
  }

  return (
    <div className="relative w-full h-screen">
      <div ref={mountRef} className="w-full h-full" />

      {/* Stats overlay */}
      <div className="absolute top-4 left-4 bg-white/10 backdrop-blur-md p-6 rounded-lg shadow-xl text-white">
        <h2 className="text-2xl font-bold mb-4">📊 Your Application Stats</h2>
        
        <div className="space-y-2">
          <div className="flex justify-between items-center">
            <span className="text-gray-300">Total Applications:</span>
            <span className="font-bold text-xl">{dashboardData?.stats.total_applications || 0}</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-yellow-400">⏳ Pending:</span>
            <span className="font-bold text-xl">{dashboardData?.stats.pending || 0}</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-green-400">✅ Accepted:</span>
            <span className="font-bold text-xl">{dashboardData?.stats.accepted || 0}</span>
          </div>
          <div className="flex justify-between items-center">
            <span className="text-red-400">❌ Rejected:</span>
            <span className="font-bold text-xl">{dashboardData?.stats.rejected || 0}</span>
          </div>
        </div>

        {dashboardData?.metrics && (
          <div className="mt-4 pt-4 border-t border-gray-600">
            <h3 className="font-semibold mb-2">📈 Metrics</h3>
            <div className="text-sm space-y-1">
              <div>Response Rate: <span className="font-bold">{dashboardData.metrics.response_rate}%</span></div>
              <div>Acceptance Rate: <span className="font-bold">{dashboardData.metrics.acceptance_rate}%</span></div>
              <div>This Week: <span className="font-bold">{dashboardData.metrics.weekly_applications}</span></div>
            </div>
          </div>
        )}
      </div>

      {/* Controls hint */}
      <div className="absolute bottom-4 right-4 bg-black/50 backdrop-blur-sm p-4 rounded-lg text-white text-sm">
        <p>🖱️ Click and drag to rotate</p>
        <p>🔍 Scroll to zoom</p>
      </div>
    </div>
  )
}

export default Dashboard3D
