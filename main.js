import { Cosmograph } from '@cosmograph/cosmograph'

const points = await (await fetch('points.arrow', { cache: 'no-store' })).arrayBuffer()

const graph = new Cosmograph(document.getElementById('graph'), {
  points,
  pointIdBy: 'id', pointIndexBy: 'index',
  pointXBy: 'x', pointYBy: 'y',
  pointColorBy: 'theme',
  pointClusterBy: 'theme', showClusterLabels: true,
  pointIncludeColumns: ['caption'],
  enableSimulation: false, pointDefaultSize: 11, backgroundColor: '#0b0d17',
  onClick: async i => {
    if (i === undefined) return
    const row = (await graph.getPointsByIndices([i])).get(0)
    document.getElementById('caption').textContent = `${row.theme}\n${row.caption}`
  },
})

await graph.dataUploaded()
graph.fitView(0, 0.15)
document.body.dataset.ready = '1'