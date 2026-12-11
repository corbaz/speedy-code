// The surface module of a footer control: it draws its label, never inverted nor underlined (a
// Button inverts under the pointer, and the footer keeps no background), and posts
// `{ isClicked: true }` as soon as the left button goes down anywhere on its region: a press is
// enough, and the region is wider than the glyph, so a click need not land on it exactly.
import type { ClientModule } from 'claude-code'

/**
 * The label drawn, its color (the terminal's own when none is given) and, for a control that shows a choice,
 * the fill behind it; `hover`, how it looks while its hover group is under the pointer (an explorer row: its
 * name and its tools).
 */
type Props = {
  label: string
  color?: string
  bold?: boolean
  backgroundColor?: string
  hover?: { scope: string; color?: string; backgroundColor?: string }
  /** The label in pieces of their own colors (Foco in light blue, on green, off red); `label` is then their whole. */
  parts?: ReadonlyArray<{ text: string; color: string }>
}

const Control: ClientModule<Props> = (props, surface) => {
  surface.onPointer(event => {
    if (event.type === 'down' && event.button === 'left') surface.post({ isClicked: true })
  })
  const { Text } = surface.elements
  if (props.parts) {
    return (
      <Text bold={props.bold} backgroundColor={props.backgroundColor} hover={props.hover}>
        {props.parts.map((part, index) => <Text key={index} color={part.color}>{part.text}</Text>)}
      </Text>
    )
  }
  return <Text color={props.color} bold={props.bold} backgroundColor={props.backgroundColor} hover={props.hover}>{props.label}</Text>
}

export default Control
