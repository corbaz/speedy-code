// The surface module of a copied image's preview in the ▾ menu beside 🖼️: the image made small, two of its
// pixels a cell (▀, the top one in the glyph's color, the bottom one in its fill), and `{ isClicked: true }`
// posted as soon as the left button goes down on it, as a footer control posts it.
import type { ClientModule } from 'claude-code'

/**
 * The thumb's size in pixels (`height` even), its pixels row by row (`rrggbb`) and, where the surface draws a
 * Raster, the same as its cells (register.tsx's rasterCells): a Raster is one element, not one a cell.
 */
type Props = { width: number; height: number; pixels: string[]; cells?: string }

const Thumb: ClientModule<Props> = (props, surface) => {
  surface.onPointer(event => {
    if (event.type === 'down' && event.button === 'left') surface.post({ isClicked: true })
  })
  const elements = surface.elements as typeof surface.elements & { Raster?: (props: { columns: number; rows: number; cells: string }) => unknown }
  const { Box, Text } = elements
  const rows = props.height / 2
  if (elements.Raster && props.cells) {
    const Raster = elements.Raster as unknown as (props: { columns: number; rows: number; cells: string }) => JSX.Element
    return <Raster columns={props.width} rows={rows} cells={props.cells} />
  }
  return (
    <Box flexDirection="column">
      {Array.from({ length: rows }, (_, row) => (
        <Text key={`row:${row}`}>
          {Array.from({ length: props.width }, (_, column) => (
            <Text key={`cell:${column}`} color={`#${props.pixels[row * 2 * props.width + column] ?? '000000'}`} backgroundColor={`#${props.pixels[(row * 2 + 1) * props.width + column] ?? '000000'}`}>▀</Text>
          ))}
        </Text>
      ))}
    </Box>
  )
}

export default Thumb
